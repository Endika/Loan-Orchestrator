import asyncio

from app.application.use_cases.create_application import CreateApplicationUseCase
from app.application.use_cases.create_pipeline import CreatePipelineUseCase
from app.infrastructure.database.session import _session_factory
from app.infrastructure.repositories.application_repository import ApplicationRepository
from app.infrastructure.repositories.pipeline_repository import PipelineRepository


async def seed_pipelines():
    async with _session_factory() as session:
        repository = PipelineRepository(session)
        use_case = CreatePipelineUseCase(repository=repository)

        pipelines = [
            {
                "name": "Default Pipeline",
                "description": "Standard pipeline with DTI, amount policy, and risk scoring",
                "steps": [
                    {"step_type": "dti_rule", "params": {"max_dti": 0.40}},
                    {
                        "step_type": "amount_policy",
                        "params": {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
                    },
                    {"step_type": "risk_scoring", "params": {"approve_threshold": 45}},
                ],
                "terminal_rules": [
                    {
                        "condition": "dti_rule.failed OR amount_policy.failed",
                        "status": "REJECTED",
                    },
                    {
                        "condition": "risk_scoring.risk <= risk_scoring.approve_threshold",
                        "status": "APPROVED",
                    },
                    {"condition": "true", "status": "NEEDS_REVIEW"},
                ],
            },
            {
                "name": "Strict Pipeline",
                "description": "More restrictive pipeline with lower thresholds",
                "steps": [
                    {"step_type": "dti_rule", "params": {"max_dti": 0.30}},
                    {
                        "step_type": "amount_policy",
                        "params": {"caps": {"ES": 25000, "FR": 20000, "DE": 30000, "OTHER": 15000}},
                    },
                    {"step_type": "risk_scoring", "params": {"approve_threshold": 35}},
                ],
                "terminal_rules": [
                    {
                        "condition": "dti_rule.failed OR amount_policy.failed",
                        "status": "REJECTED",
                    },
                    {
                        "condition": "risk_scoring.risk <= risk_scoring.approve_threshold",
                        "status": "APPROVED",
                    },
                    {"condition": "true", "status": "NEEDS_REVIEW"},
                ],
            },
            {
                "name": "Lenient Pipeline",
                "description": "More permissive pipeline with higher thresholds",
                "steps": [
                    {"step_type": "dti_rule", "params": {"max_dti": 0.50}},
                    {
                        "step_type": "amount_policy",
                        "params": {"caps": {"ES": 40000, "FR": 35000, "DE": 45000, "OTHER": 30000}},
                    },
                    {"step_type": "risk_scoring", "params": {"approve_threshold": 60}},
                ],
                "terminal_rules": [
                    {
                        "condition": "dti_rule.failed OR amount_policy.failed",
                        "status": "REJECTED",
                    },
                    {
                        "condition": "risk_scoring.risk <= risk_scoring.approve_threshold",
                        "status": "APPROVED",
                    },
                    {"condition": "true", "status": "NEEDS_REVIEW"},
                ],
            },
            {
                "name": "Complete Pipeline",
                "description": "Full pipeline including sentiment check",
                "steps": [
                    {"step_type": "dti_rule", "params": {"max_dti": 0.40}},
                    {
                        "step_type": "amount_policy",
                        "params": {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
                    },
                    {
                        "step_type": "sentiment_check",
                        "params": {
                            "risky_keywords": ["gambling", "crypto", "speculation", "betting"]
                        },
                    },
                    {"step_type": "risk_scoring", "params": {"approve_threshold": 45}},
                ],
                "terminal_rules": [
                    {
                        "condition": "dti_rule.failed OR amount_policy.failed OR sentiment_check.failed",
                        "status": "REJECTED",
                    },
                    {
                        "condition": "risk_scoring.risk <= risk_scoring.approve_threshold",
                        "status": "APPROVED",
                    },
                    {"condition": "true", "status": "NEEDS_REVIEW"},
                ],
            },
            {
                "name": "DTI Only Pipeline",
                "description": "Simple pipeline with only DTI check",
                "steps": [
                    {"step_type": "dti_rule", "params": {"max_dti": 0.40}},
                ],
                "terminal_rules": [
                    {"condition": "dti_rule.failed", "status": "REJECTED"},
                    {"condition": "true", "status": "APPROVED"},
                ],
            },
            {
                "name": "Amount Policy Only",
                "description": "Simple pipeline with only amount policy check",
                "steps": [
                    {
                        "step_type": "amount_policy",
                        "params": {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}},
                    },
                ],
                "terminal_rules": [
                    {"condition": "amount_policy.failed", "status": "REJECTED"},
                    {"condition": "true", "status": "APPROVED"},
                ],
            },
        ]

        created_pipelines = []
        for pipeline_data in pipelines:
            try:
                pipeline = await use_case.execute(
                    name=pipeline_data["name"],
                    steps=pipeline_data["steps"],
                    terminal_rules=pipeline_data["terminal_rules"],
                )
                created_pipelines.append(pipeline)
                print(f"✓ Created pipeline: {pipeline.name} (ID: {pipeline.id})")
            except Exception as e:
                await session.rollback()
                print(f"✗ Failed to create pipeline {pipeline_data['name']}: {e}")

        if created_pipelines:
            await session.commit()
        print(f"\n✓ Created {len(created_pipelines)} pipelines successfully!")
        return created_pipelines


async def seed_applications():
    async with _session_factory() as session:
        repository = ApplicationRepository(session)
        use_case = CreateApplicationUseCase(repository=repository)

        applications = [
            {
                "applicant_name": "Ana García",
                "amount": 12000.0,
                "monthly_income": 4000.0,
                "declared_debts": 500.0,
                "country": "ES",
                "loan_purpose": "Home renovation",
            },
            {
                "applicant_name": "Luis Martínez",
                "amount": 28000.0,
                "monthly_income": 2000.0,
                "declared_debts": 1200.0,
                "country": "FR",
                "loan_purpose": "Business expansion",
            },
            {
                "applicant_name": "Eva Schneider",
                "amount": 15000.0,
                "monthly_income": 5000.0,
                "declared_debts": 200.0,
                "country": "DE",
                "loan_purpose": "Car purchase",
            },
            {
                "applicant_name": "Marco Rossi",
                "amount": 8000.0,
                "monthly_income": 3000.0,
                "declared_debts": 800.0,
                "country": "OTHER",
                "loan_purpose": "Education expenses",
            },
            {
                "applicant_name": "Sophie Dubois",
                "amount": 22000.0,
                "monthly_income": 3500.0,
                "declared_debts": 1000.0,
                "country": "FR",
                "loan_purpose": "Wedding expenses",
            },
            {
                "applicant_name": "Carlos López",
                "amount": 18000.0,
                "monthly_income": 4500.0,
                "declared_debts": 600.0,
                "country": "ES",
                "loan_purpose": "Medical expenses",
            },
            {
                "applicant_name": "Test High DTI",
                "amount": 25000.0,
                "monthly_income": 2000.0,
                "declared_debts": 1500.0,
                "country": "ES",
                "loan_purpose": "Debt consolidation",
            },
            {
                "applicant_name": "Test Risky Purpose",
                "amount": 10000.0,
                "monthly_income": 4000.0,
                "declared_debts": 300.0,
                "country": "ES",
                "loan_purpose": "gambling and crypto speculation",
            },
        ]

        created_applications = []
        for app_data in applications:
            try:
                application = await use_case.execute(
                    applicant_name=app_data["applicant_name"],
                    amount=app_data["amount"],
                    monthly_income=app_data["monthly_income"],
                    declared_debts=app_data["declared_debts"],
                    country=app_data["country"],
                    loan_purpose=app_data["loan_purpose"],
                )
                created_applications.append(application)
                print(
                    f"✓ Created application: {application.applicant_name} "
                    f"(ID: {application.id}, Amount: {application.amount})"
                )
            except Exception as e:
                await session.rollback()
                print(f"✗ Failed to create application {app_data['applicant_name']}: {e}")

        if created_applications:
            await session.commit()
        print(f"\n✓ Created {len(created_applications)} applications successfully!")
        return created_applications


async def main():
    print("=" * 60)
    print("Seeding database with sample data...")
    print("=" * 60)
    print()

    print("Creating pipelines...")
    print("-" * 60)
    pipelines = await seed_pipelines()
    print()

    print("Creating applications...")
    print("-" * 60)
    applications = await seed_applications()
    print()

    print("=" * 60)
    print("Database seeding completed!")
    print("=" * 60)
    print(f"Total pipelines created: {len(pipelines)}")
    print(f"Total applications created: {len(applications)}")
    print()
    print("You can now use these pipelines and applications to test the system.")


if __name__ == "__main__":
    asyncio.run(main())
