import json
import os
import requests

def test_trust_report_end_to_end():
    print("Running e2e Trust Report integration test...")
    
    demo_dir = "tests/fixtures/demo_set"
    
    with open(os.path.join(demo_dir, "V1_Author_Draft.docx"), "rb") as v1:
        with open(os.path.join(demo_dir, "V2_Editor_Pass.docx"), "rb") as v2:
            with open(os.path.join(demo_dir, "V4_Printer_Candidate_A.idml"), "rb") as v4a:
                with open(os.path.join(demo_dir, "V4_Printer_Candidate_B.idml"), "rb") as v4b:
                    with open(os.path.join(demo_dir, "corrections_list.json"), "rb") as corr:
                        
                        files = [
                            ("files", ("V1.docx", v1, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
                            ("files", ("V2.docx", v2, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
                            ("files", ("V4A.idml", v4a, "application/octet-stream")),
                            ("files", ("V4B.idml", v4b, "application/octet-stream")),
                            ("corrections_file", ("corrections_list.json", corr, "application/json"))
                        ]
                        
                        res = requests.post("http://localhost:8000/pipeline/run", files=files)
                        assert res.status_code == 200, f"Failed: {res.text}"
                        report = res.json()
                        
                        # 1. Zero corrections with empty desc/target
                        timeline = report['section_2_corrections']['timeline_items']
                        assert len(timeline) > 0, "No timeline items found! Did the endpoint return empty items?"
                        for c in timeline:
                            assert c['description'], f"Correction {c['correction_id']} has empty description"
                            assert c['target_text'], f"Correction {c['correction_id']} has empty target_text"
                            
                        # 2. Zero meaningful changes with empty before/after text
                        mc = report['section_3_meaningful_changes']
                        all_changes = mc['content_changes'] + mc['high_priority_numeric_diffs'] + mc['relocated_blocks']
                        assert len(all_changes) > 0, "No meaningful changes found!"
                        
                        # Bug 1 Regression Test: Assert unified modifications
                        block_pair_seen = set()
                        for c in all_changes:
                            has_text = bool(c.get('before_text')) or bool(c.get('after_text'))
                            assert has_text, f"Meaningful change {c['diff_id']} has empty before/after text"
                            
                            # Modified blocks (b0003, b0004) should have both
                            if c['diff_type'] == 'content_change' or c['diff_type'] == 'numeric_reference':
                                assert bool(c.get('before_text')) and bool(c.get('after_text')), f"Block {c['source_block_id'] or c['target_block_id']} must have both before and after text"
                            
                            b_id = c.get('source_block_id') or c.get('target_block_id')
                            if b_id:
                                pair_key = f"{c.get('source_version_id')}_{c.get('target_version_id')}_{b_id}"
                                assert pair_key not in block_pair_seen, f"Duplicate change record found for block {b_id} between {c.get('source_version_id')} and {c.get('target_version_id')}"
                                block_pair_seen.add(pair_key)
                            
                        # 3. Zero review-queue items with raw UUID labels
                        queue = report['section_5_review_queue']['queue_items']
                        assert len(queue) > 0, "No review queue items found!"
                        for q in queue:
                            label = q.get('resolved_label', '')
                            # C1, C2 etc are in the JSON file. If it doesn't match, it returns "Correction ID: {uuid}"
                            assert "Correction ID:" not in label, f"Found raw UUID label: {label}"
                            assert label != "", "Label is empty"
                            
                        # 4. PDF export generates a non-empty file
                        pdf_res = requests.post("http://localhost:8000/export/pdf", json=report)
                        assert pdf_res.status_code == 200, f"PDF export failed: {pdf_res.text}"
                        assert len(pdf_res.content) > 100, "PDF is suspiciously small"
                        assert pdf_res.content.startswith(b"%PDF-"), "PDF missing signature"
                        
    print("All integration tests passed!")

if __name__ == "__main__":
    test_trust_report_end_to_end()
