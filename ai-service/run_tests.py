from tests.test_extractors import test_docx_extractor, test_pdf_extractor, test_epub_extractor, test_indd_extractor
import traceback

def run_tests():
    tests = [
        test_docx_extractor,
        test_pdf_extractor,
        test_epub_extractor,
        test_indd_extractor
    ]
    
    passed = 0
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__}")
            traceback.print_exc()
            
    print(f"Tests passed: {passed}/{len(tests)}")

if __name__ == '__main__':
    run_tests()
