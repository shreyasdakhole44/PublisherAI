from tests.test_correction_tracker import test_exact_match, test_fuzzy_match, test_tracker_lifecycle, test_tracker_retained, test_tracker_applied, test_parsers

if __name__ == '__main__':
    test_exact_match()
    test_fuzzy_match()
    test_tracker_lifecycle()
    test_tracker_retained()
    test_tracker_applied()
    test_parsers()
    print('All correction tracker tests passed!')
