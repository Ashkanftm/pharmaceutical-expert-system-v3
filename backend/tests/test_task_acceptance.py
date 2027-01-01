import unittest

from pharma_expert.application.task_acceptance import (
    AcceptanceCheckStatus,
    evaluate_acceptance_check,
    evaluate_acceptance_checks,
)


class TaskAcceptanceTests(unittest.TestCase):
    def test_json_pointer_equality_passes_for_nested_values(self):
        result = {"review": {"complete": True, "count": 2}}
        check = evaluate_acceptance_check(
            "json-pointer:/review/complete == true", result
        )
        self.assertEqual(check.status, AcceptanceCheckStatus.PASSED)

    def test_json_pointer_uses_rfc6901_escaping_and_array_indexes(self):
        result = {"a/b": [{"~key": "ready"}]}
        check = evaluate_acceptance_check(
            'json-pointer:/a~1b/0/~0key == "ready"', result
        )
        self.assertEqual(check.status, AcceptanceCheckStatus.PASSED)

    def test_empty_pointer_compares_the_complete_result(self):
        check = evaluate_acceptance_check('json-pointer: == "result"', "result")
        self.assertEqual(check.status, AcceptanceCheckStatus.PASSED)

    def test_missing_pointer_fails(self):
        check = evaluate_acceptance_check(
            "json-pointer:/missing == true", {"present": True}
        )
        self.assertEqual(check.status, AcceptanceCheckStatus.FAILED)

    def test_boolean_and_integer_are_not_interchangeable(self):
        check = evaluate_acceptance_check("json-pointer:/value == 1", {"value": True})
        self.assertEqual(check.status, AcceptanceCheckStatus.FAILED)

    def test_natural_language_is_not_guessed(self):
        check = evaluate_acceptance_check("required fields checked", {"complete": True})
        self.assertEqual(check.status, AcceptanceCheckStatus.NOT_EVALUABLE)

    def test_invalid_json_literal_is_not_evaluable(self):
        check = evaluate_acceptance_check(
            "json-pointer:/complete == yes", {"complete": True}
        )
        self.assertEqual(check.status, AcceptanceCheckStatus.NOT_EVALUABLE)

    def test_non_standard_and_non_finite_json_numbers_are_not_evaluable(self):
        for literal in ("NaN", "Infinity", "-Infinity", "1e999"):
            with self.subTest(literal=literal):
                check = evaluate_acceptance_check(
                    f"json-pointer:/value == {literal}", {"value": 1}
                )
                self.assertEqual(check.status, AcceptanceCheckStatus.NOT_EVALUABLE)

    def test_non_finite_handler_values_are_not_evaluable(self):
        check = evaluate_acceptance_check(
            "json-pointer:/value == 1", {"value": float("inf")}
        )
        self.assertEqual(check.status, AcceptanceCheckStatus.NOT_EVALUABLE)

    def test_array_pointer_indexes_require_ascii_decimal_digits(self):
        check = evaluate_acceptance_check(
            "json-pointer:/values/٠ == \"ready\"", {"values": ["ready"]}
        )
        self.assertEqual(check.status, AcceptanceCheckStatus.FAILED)

    def test_multiple_checks_preserve_order(self):
        checks = evaluate_acceptance_checks(
            (
                "json-pointer:/complete == true",
                "json-pointer:/count == 3",
            ),
            {"complete": True, "count": 2},
        )
        self.assertEqual(
            tuple(item.status for item in checks),
            (AcceptanceCheckStatus.PASSED, AcceptanceCheckStatus.FAILED),
        )

    def test_non_tuple_checks_are_rejected(self):
        with self.assertRaises(TypeError):
            evaluate_acceptance_checks([], {})  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
