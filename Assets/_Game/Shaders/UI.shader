Shader "WIS/UI"
{
    Properties { [PerRendererData] _MainTex ("Texture", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" "PreviewType"="Plane" "CanUseSpriteAtlas"="True" }
        Cull Off ZWrite Off ZTest Always Blend One OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            struct A { float4 p : POSITION; float4 c : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float4 c : COLOR; float2 uv : TEXCOORD0; };
            V vert(A a) { V o; o.p = UnityObjectToClipPos(a.p); o.c = a.c; o.uv = a.uv; return o; }
            float4 frag(V i) : SV_Target { float4 c = tex2D(_MainTex, i.uv) * i.c; c.rgb *= c.a; return c; }
            ENDHLSL
        }
    }
}
