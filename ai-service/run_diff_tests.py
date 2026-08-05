from tests.test_diff_engine import test_relocation, test_semantic_classification, test_chain_api

if __name__ == '__main__':
    test_relocation()
    test_semantic_classification()
    test_chain_api()
    print('All diff tests passed!')
