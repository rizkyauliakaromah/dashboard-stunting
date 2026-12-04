"""Utilitas tampilan grafik Plotly dan komponen cerita data PantauBalita."""

from __future__ import annotations

from typing import Callable, Optional

import plotly.graph_objects as go
import streamlit as st


def style_plotly_figure(
    fig: go.Figure,
    title: str,
    x_title: str = "",
    y_title: str = "",
    height: int = 430,
    show_legend: bool = True,
) -> go.Figure:
    """Menerapkan tata letak Plotly yang bersih, konsisten, dan berbahasa Indonesia."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=16, color="#0F172A", family="sans-serif"),
            x=0.0,
            xanchor="left",
        ),
        xaxis_title=x_title,
        yaxis_title=y_title,
        height=height,
        template="plotly_white",
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            font=dict(size=12, color="#334155"),
        ),
        margin=dict(l=55, r=25, t=65, b=50),
        font=dict(color="#1E293B", size=12),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, font_color="#0F172A"),
    )
    return fig


def render_insight_banner(text: str) -> None:
    """Menampilkan satu kalimat insight utama di bagian atas setiap halaman."""
    st.html(
        f"""
        <div style="
            background: linear-gradient(120deg, #FFF5F7 0%, #FCE7EC 100%);
            border: 1.5px solid #F3C4CF;
            border-radius: 16px;
            padding: 15px 20px;
            margin-bottom: 16px;
            color: #1F2937;
            font-size: 14.5px;
            line-height: 1.55;
            box-shadow: 0 3px 12px rgba(142, 27, 58, 0.06);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
        ">
            <div>
                <strong style="color:#8E1B3A;">💡 Insight Utama:</strong> {text}
            </div>
            <svg width="42" height="30" viewBox="0 0 42 30" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;opacity:0.45;">
                <rect x="2" y="18" width="8" height="10" rx="2" fill="#D97A90"/>
                <rect x="14" y="11" width="8" height="17" rx="2" fill="#D97A90"/>
                <rect x="26" y="4" width="8" height="24" rx="2" fill="#C95872"/>
            </svg>
        </div>
        """
    )


def render_chart_with_story(
    fig: go.Figure,
    why_text: str,
    explain_fn: Optional[Callable[[], str]] = None,
    button_key: Optional[str] = None,
) -> None:
    """Menampilkan grafik Plotly beserta keterangan 'Mengapa grafik ini?' dan tombol penjelas."""
    st.plotly_chart(fig, width="stretch")
    st.caption(f"**Mengapa grafik ini?** {why_text}")

    if explain_fn is not None and button_key is not None:
        state_key = f"explain_open_{button_key}"
        if st.button("Jelaskan grafik ini", key=f"btn_{button_key}", type="secondary"):
            st.session_state[state_key] = not st.session_state.get(state_key, False)
        if st.session_state.get(state_key, False):
            explanation = explain_fn()
            st.info(f"**Penjelasan Sobat Pantau:** {explanation}")

