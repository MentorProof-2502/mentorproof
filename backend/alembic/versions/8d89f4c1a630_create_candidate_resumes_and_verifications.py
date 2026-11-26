"""Create candidate resumes and expert verification records."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "8d89f4c1a630"
down_revision = "68119bb95e84"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "candidate_resumes",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("professional_title", sa.String(255)),
        sa.Column("summary", sa.Text()),
        sa.Column("experience_description", sa.Text()),
        sa.Column("education", sa.Text()),
        sa.Column("portfolio_url", sa.Text()),
        sa.Column("other_links", postgresql.JSONB(none_as_null=True)),
        sa.Column("job_preferences", postgresql.JSONB(none_as_null=True)),
        sa.Column("visibility", sa.String(20), nullable=False, server_default="private"),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("status IN ('draft', 'published', 'hidden')", name="ck_resumes_status"),
        sa.CheckConstraint("visibility IN ('private', 'public')", name="ck_resumes_visibility"),
    )
    op.create_table(
        "expert_verifications",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_tag_id", sa.Uuid(), sa.ForeignKey("skill_tags.id", ondelete="CASCADE"), nullable=False),
        sa.Column("expert_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("comment", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint(
            "status IN ('pending', 'verified', 'rejected', 'revoked')",
            name="ck_expert_verifications_status",
        ),
        sa.CheckConstraint("user_id <> expert_id", name="ck_expert_verifications_different_users"),
        sa.CheckConstraint("expires_at > verified_at", name="ck_expert_verifications_expiration"),
        sa.CheckConstraint(
            "status <> 'verified' OR (expert_id IS NOT NULL AND verified_at IS NOT NULL)",
            name="ck_expert_verifications_decision",
        ),
    )
    op.create_index("ix_expert_verifications_user_skill", "expert_verifications", ["user_id", "skill_tag_id"])


def downgrade() -> None:
    op.drop_table("expert_verifications")
    op.drop_table("candidate_resumes")
