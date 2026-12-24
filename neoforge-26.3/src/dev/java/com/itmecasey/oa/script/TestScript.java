package com.itmecasey.oa.script;

/** The scripting object as ModJS or KubeJS would hand it out, for the self test. */
public final class TestScript {
    private TestScript() {
    }

    public static OaApi api(String owner) {
        return new OaApi(owner);
    }
}
