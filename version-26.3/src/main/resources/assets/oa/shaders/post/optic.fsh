#version 330
#extension GL_ARB_separate_shader_objects : require

#include <minecraft:globals.glsl>

uniform sampler2D InSampler;

layout(location = 0) in vec2 texCoord;

layout(std140) uniform SamplerInfo {
    vec2 OutSize;
    vec2 InSize;
};

// the picture's color where it is dark, half lit and bright, and how much grain and bloom it has
layout(std140) uniform OpticConfig {
    vec4 Low;
    vec4 Mid;
    vec4 High;
    vec4 Grain;
    vec4 Side;
};

layout(location = 0) out vec4 fragColor;

float luma(vec2 at) {
    return dot(texture(InSampler, at).rgb, vec3(0.3, 0.59, 0.11));
}

void main() {
    vec2 texel = 1.0 / InSize;
    // how far from the middle, in screen heights
    vec2 from = (texCoord - 0.5) * vec2(InSize.x / InSize.y, 1.0);
    float out_ = length(from);
    if (Side.x > 0.0 && out_ > Side.x) {
        fragColor = vec4(texture(InSampler, texCoord).rgb * Side.y, 1.0);
        return;
    }
    vec2 at = Grain.z > 1.0 ? (floor(texCoord * InSize / Grain.z) + 0.5) * Grain.z / InSize : texCoord;
    float light = luma(at);
    float soft = Grain.w * smoothstep(0.25, 0.6, out_);
    if (soft > 0.0) {
        float around = luma(at + texel * vec2(3.0, 0.0)) + luma(at - texel * vec2(3.0, 0.0)) + luma(at + texel * vec2(0.0, 3.0)) + luma(at - texel * vec2(0.0, 3.0));
        light = mix(light, around * 0.25, soft);
    }
    if (Side.z > 0.0) {
        light = 1.0 - light;
    }
    // what is much brighter than the rest spills over its edges
    float spill = 0.0;
    for (int ring = 1; ring <= 3; ring++) {
        float far = float(ring) * 3.0;
        for (int i = 0; i < 8; i++) {
            float turn = float(i) * 0.785398;
            spill += max(luma(at + vec2(cos(turn), sin(turn)) * texel * far) - 0.72, 0.0) / float(ring);
        }
    }
    light = clamp(light + spill * 0.25 * Grain.y, 0.0, 1.0);
    vec2 dot_ = floor(texCoord * InSize / 2.0);
    float noise = fract(sin(dot(dot_ + floor(GameTime * 24000.0) * 17.0, vec2(12.9898, 78.233))) * 43758.5453);
    light = clamp(light + (noise - 0.5) * Grain.x * (1.4 - light), 0.0, 1.0);
    vec3 color = light < 0.5 ? mix(Low.rgb, Mid.rgb, light * 2.0) : mix(Mid.rgb, High.rgb, light * 2.0 - 1.0);
    fragColor = vec4(color, 1.0);
}
