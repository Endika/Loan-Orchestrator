from app.domain.entities.application import Application


class TestApplication:
    def test_calculate_dti_normal_case(self):
        app = Application(
            id=1,
            applicant_name="Test",
            amount=10000,
            monthly_income=4000,
            declared_debts=500,
            country="ES",
            loan_purpose="Test",
        )
        dti = app.calculate_dti()
        assert dti == 0.125  # 500 / 4000 = 0.125

    def test_calculate_dti_zero_income(self):
        app = Application(
            id=1,
            applicant_name="Test",
            amount=10000,
            monthly_income=0,
            declared_debts=500,
            country="ES",
            loan_purpose="Test",
        )
        dti = app.calculate_dti()
        assert dti == float("inf")

    def test_calculate_dti_high_debt(self):
        app = Application(
            id=1,
            applicant_name="Test",
            amount=10000,
            monthly_income=2000,
            declared_debts=1200,
            country="ES",
            loan_purpose="Test",
        )
        dti = app.calculate_dti()
        assert dti == 0.60  # 1200 / 2000 = 0.60
