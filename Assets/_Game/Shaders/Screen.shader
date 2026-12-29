Shader "WIS/Screen"
{
    // The last step: the small picture is bent, stained, dithered down to 15-bit colour, then the text goes on top.
    Properties
    {
        [PerRendererData] _MainTex ("Unused", 2D) = "white" {}
        _World ("World", 2D) = "black" {}
        _Ui ("Text", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "Queue"="Overlay" "RenderType"="Opaque" }
        Cull Off ZWrite Off ZTest Always Blend Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 4.0
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _World, _Ui;
            float4 _World_TexelSize;
            float4 _Tint; float4 _Fx; // wobble, chroma, pulse, noise
            float4 _Fx2;              // fade, bars, time, breath
            float4 _Look;             // dither, scanlines, curve, brightness
            float4 _Flash;            // rgb, amount
            float4 _Tug;              // left, right, red, detect
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(float4 p : POSITION, float2 uv : TEXCOORD0) { V o; o.p = UnityObjectToClipPos(p); o.uv = uv; return o; }
            float h(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }
            static const float bayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
            float4 frag(V i) : SV_Target
            {
                float2 uv = i.uv;
                float edge = 1;
                if (_Look.z > 0)
                {
                    float2 q = uv * 2 - 1; q *= 1 + _Look.z * .045 * dot(q.yx, q.yx); uv = q * .5 + .5;
                    float2 e = smoothstep(0, .004, uv) * smoothstep(0, .004, 1 - uv); edge = e.x * e.y;
                }
                float2 res = _World_TexelSize.zw, px = floor(uv * res), t = _Fx2.z;
                float2 w = (px + .5) / res, c = w - .5;
                float r2 = dot(c, c);
                // the room breathes, then the walls swim
                w = .5 + c * (1 - _Fx2.w * (.012 + .010 * sin(t.x * 1.1)) );
                w.x += sin(w.y * 19 + t.x * 1.6) * .0035 * _Fx.x + sin(w.y * 7 - t.x * .8) * .004 * _Fx.x;
                w.y += sin(w.x * 13 + t.x * 1.2) * .003 * _Fx.x;
                float2 ca = c * (.006 + r2 * .02) * _Fx.y;
                float3 col = float3(tex2D(_World, w + ca).r, tex2D(_World, w).g, tex2D(_World, w - ca).b);
                col *= _Tint.rgb * _Look.w;
                // heartbeat round the edges, and the pull at one side
                float vig = smoothstep(.16, .62, r2);
                float beat = pow(max(0, sin(t.x * 3.6)), 6) + .6 * pow(max(0, sin(t.x * 3.6 + .9)), 8);
                col *= 1 - vig * (.42 + _Fx.z * .5 * beat);
                col = lerp(col, float3(.30, .01, .01), vig * _Fx.z * .35 * beat);
                float3 warm = lerp(float3(1, .62, .22), float3(.85, .08, .05), _Tug.z);
                float side = saturate(1 - uv.x * 3.2) * _Tug.x + saturate(uv.x * 3.2 - 2.2) * _Tug.y;
                col += warm * side * side * .55;
                col += (h(px + floor(t.x * 24) * 7.13) - .5) * (.045 + _Fx.w);
                col = lerp(col, _Flash.rgb, _Flash.w);
                col *= _Fx2.x;
                float bar = _Fx2.y * .105;
                if (uv.y < bar || uv.y > 1 - bar) col = 0;
                // 15-bit colour with the console's ordered dither
                if (_Look.x > 0)
                {
                    float b = (bayer[(int)fmod(px.x, 4) + 4 * (int)fmod(px.y, 4)] + .5) / 16 - .5;
                    float3 d = floor(saturate(col) * 31 + .5 + b * .95) / 31;
                    col = lerp(col, d, _Look.x);
                }
                float4 ui = tex2D(_Ui, (px + .5) / res);
                col = col * (1 - ui.a) + ui.rgb;
                float line_ = 1 - _Look.y * .22 * (.5 + .5 * cos(uv.y * res.y * 6.28318));
                return float4(saturate(col) * line_ * edge, 1);
            }
            ENDHLSL
        }
    }
}
