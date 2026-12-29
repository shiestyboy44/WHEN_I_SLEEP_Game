Shader "WIS/Sky"
{
    Properties { _Dummy ("", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Background" "RenderType"="Background" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull Off ZWrite Off ZTest Always
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4 _SkyTop, _SkyHor, _SkyLow, _SkyCloud, _SkyMoonCol, _SkyK; // k: cloud amount, stars, moon, time
            CBUFFER_START(UnityPerMaterial) float _Dummy; CBUFFER_END
            struct V { float4 pos : SV_POSITION; float3 d : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.d = p.xyz; o.pos = TransformObjectToHClip(p.xyz); return o; }
            float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
            float fbm(float2 p) { float a = .5, s = 0; for (int i = 0; i < 4; i++) { s += a * n(p); p *= 2.03; a *= .5; } return s; }
            float4 frag(V i) : SV_Target
            {
                float3 d = normalize(i.d); float y = d.y;
                float3 c = y > 0 ? lerp(_SkyHor.rgb, _SkyTop.rgb, pow(saturate(y), .5)) : lerp(_SkyHor.rgb, _SkyLow.rgb, saturate(-y * 8));
                if (y > 0)
                {
                    float2 p = d.xz / (y + .1);
                    float st = step(.9965, h(floor(d.xz / (y + .35) * 70))) * _SkyK.y * smoothstep(.04, .3, y);
                    st *= .7 + .3 * sin(_SkyK.w * 2 + h(floor(d.xz / (y + .35) * 70)) * 900);
                    float cl = fbm(p * .8 + float2(_SkyK.w * .01, _SkyK.w * .004));
                    float k = smoothstep(.62 - _SkyK.x * .4, 1 - _SkyK.x * .3, cl) * smoothstep(0, .22, y);
                    float3 md = normalize(float3(-.42, .36, .83)); float m = dot(d, md);
                    c += _SkyMoonCol.rgb * pow(max(m, 0), 90) * .18 * _SkyK.z;
                    c = lerp(c, _SkyCloud.rgb + _SkyMoonCol.rgb * pow(max(m, 0), 12) * .12 * _SkyK.z, k * .9);
                    c += st * (1 - k) * float3(.8, .85, .8);
                    float2 mp = d.xy * 90;
                    c = lerp(c, _SkyMoonCol.rgb * (.7 + .3 * n(mp)), smoothstep(.9988, .9991, m) * _SkyK.z * (1 - k * .85));
                }
                return float4(c, 1);
            }
            ENDHLSL
        }
    }
}
