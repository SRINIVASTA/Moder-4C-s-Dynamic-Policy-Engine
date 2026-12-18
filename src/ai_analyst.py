import os
from typing import Optional
import pandas as pd
from src.schemas import PolicyConfig

class UnderwritingAICopilot:
    """Optional Google Gemini Risk Analyst with deterministic fallback."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")

    @property
    def is_enabled(self) -> bool:
        return bool(self.api_key and self.api_key.strip())

    def generate_executive_brief(self, df_evaluated: pd.DataFrame, policy: PolicyConfig) -> str:
        total = len(df_evaluated)
        counts = df_evaluated["Decision"].value_counts()
        approved = int(counts.get("Approved", 0))
        app_rate = round((approved / total) * 100, 1) if total > 0 else 0.0
        declines = counts[counts.index != "Approved"].to_dict()

        # Pre-calculate exact decline shares in Python to prevent LLM math errors
        total_declines = total - approved
        decline_breakdown = (
            {
                reason: f"{count} loans ({round((count / total_declines) * 100, 1)}% of declines)"
                for reason, count in declines.items()
            }
            if total_declines > 0
            else {}
        )

        # Deterministic Fallback (Runs when no Gemini API Key is provided)
        if not self.is_enabled:
            top_bottleneck = max(declines, key=declines.get) if declines else "None (100% Approved)"
            return (
                f"**[Standard Rule-Based Audit Summary]**\n\n"
                f"- **Portfolio Volume:** Evaluated **{total}** applications under policy `{policy.policy_id}`.\n"
                f"- **Approval Performance:** **{approved}** approved (**{app_rate}%** approval rate).\n"
                f"- **Primary Bottleneck:** `{top_bottleneck}`.\n"
                f"- *Tip: Enter a Google Gemini API key in the sidebar to unlock AI risk commentary and policy sensitivity recommendations.*"
            )

        # AI-Enhanced Analysis (Runs when Gemini API Key is provided)
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.api_key)
        prompt = f"""
        You are a Senior US Mortgage Underwriting Risk Officer reviewing a batch audit.
        Analyze these deterministic 4C's underwriting results and provide a concise 4-bullet executive memo:
        1. Portfolio health & approval rate assessment
        2. Primary 4C's bottleneck driving declines
        3. Specific policy threshold adjustment to safely optimize volume without excessive credit risk
        4. Compliance note regarding ECOA Adverse Action distribution

        IMPORTANT: Use only the pre-calculated figures and percentages provided below; do not perform independent arithmetic.

        Policy ID: {policy.policy_id}
        Thresholds: Min FICO={policy.min_fico_score}, Max DTI={policy.max_dti_ratio:.0%}, Max LTV={policy.max_ltv_ratio}%, Min Tenure={policy.min_employment_years} yrs
        Total Applications: {total}
        Approved: {approved} ({app_rate}%)
        Total Declined: {total_declines}
        Decline Breakdown: {decline_breakdown}
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )
        return response.text
