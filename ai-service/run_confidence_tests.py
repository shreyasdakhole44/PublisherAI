from tests.test_confidence_engine import test_formula_exact_clean, test_formula_warnings, test_formula_weak_semantic, test_integration_human_review_queue

if __name__ == '__main__':
    test_formula_exact_clean()
    test_formula_warnings()
    test_formula_weak_semantic()
    test_integration_human_review_queue()
    print('All confidence engine tests passed!')
