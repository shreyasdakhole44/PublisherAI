from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json

from database import init_db, save_report, get_report, save_chat_message, get_chat_history
from assistant.service import generate_chat_response, check_rate_limit

init_db()

from extractors.docx_extractor import DocxExtractor
from extractors.pdf_extractor import PdfExtractor
from extractors.epub_extractor import EpubExtractor
from extractors.indd_extractor import InddExtractor
from normalization.pipeline import run_normalization_pipeline
from models import DocumentModel

app = FastAPI(title="PublisherTrust AI - Document Normalization")

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    print(f"OMG VALIDATION ERROR: {exc.errors()}")
    return JSONResponse(status_code=400, content={"detail": str(exc.errors())})

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    import traceback
    print("GLOBAL UNHANDLED ERROR:")
    traceback.print_exc()
    return JSONResponse(status_code=500, content={"detail": f"Internal Server Error: {str(exc)}"})

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://publisherai.netlify.app",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_origin_regex=r"https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from auth import router as auth_router
app.include_router(auth_router)

@app.post("/normalize", response_model=DocumentModel)
async def normalize_document(
    file: UploadFile = File(...),
    version_id: str = Form(...),
    format: str = Form(...)
):
    format_upper = format.upper()
    file_bytes = await file.read()
    
    # 1. Validate magic bytes
    is_zip = file_bytes.startswith(b'PK\x03\x04')
    is_pdf = file_bytes.startswith(b'%PDF-')
    
    if format_upper == 'PDF' and not is_pdf:
        raise HTTPException(status_code=400, detail="Format specified as PDF but file magic bytes do not match %PDF-.")
    if format_upper in ['DOCX', 'EPUB', 'IDML'] and not is_zip:
        raise HTTPException(status_code=400, detail=f"Format specified as {format_upper} but file is not a valid ZIP archive.")
        
    warnings = []
    
    # 2. Route to extractor
    extractor = None
    if format_upper == 'DOCX':
        extractor = DocxExtractor()
    elif format_upper == 'PDF':
        extractor = PdfExtractor()
    elif format_upper == 'EPUB':
        extractor = EpubExtractor()
    elif format_upper == 'INDD' or file.filename.lower().endswith(".indd"):
        raise HTTPException(status_code=400, detail="Raw .indd files are not supported. Please export to .idml first.")
    elif format_upper == 'IDML':
        extractor = InddExtractor()
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format override: {format_upper}")
        
    raw_blocks, extraction_warnings = extractor.extract(file_bytes, file.filename)
    warnings.extend(extraction_warnings)
    
    # 3. Normalization Pipeline
    normalized_blocks = run_normalization_pipeline(raw_blocks)
    
    return DocumentModel(
        version_id=version_id,
        blocks=normalized_blocks,
        extraction_warnings=warnings
    )

from diff_engine.schema import ChainDiffRequest, ChainDiffReport, DiffType, SeverityLevel
from diff_engine.alignment import align_and_detect_relocations
from diff_engine.semantic import classify_pair
import uuid

@app.post("/diff/chain", response_model=ChainDiffReport)
def diff_chain(request: ChainDiffRequest):
    docs = request.documents
    if len(docs) < 2:
        raise HTTPException(status_code=400, detail="At least 2 documents are required for a chain diff.")
        
    chain_id = str(uuid.uuid4())
    version_pair_diffs = {}
    
    total_meaningful = 0
    suppressed_layout = 0
    high_priority_numeric = 0
    
    for i in range(len(docs) - 1):
        v1 = docs[i]
        v2 = docs[i+1]
        
        pair_key = f"{v1.version_id}_to_{v2.version_id}"
        pair_results = []
        
        aligned = align_and_detect_relocations(v1.blocks, v2.blocks)
        for b1, b2, is_relocated in aligned:
            result = classify_pair(v1.version_id, v2.version_id, b1, b2, is_relocated)
            pair_results.append(result)
            
            if result.diff_type == DiffType.layout_only:
                suppressed_layout += 1
            elif result.diff_type == DiffType.numeric_reference:
                high_priority_numeric += 1
                total_meaningful += 1
            elif result.diff_type in (DiffType.content_change, DiffType.added, DiffType.deleted, DiffType.relocated):
                total_meaningful += 1
                
        version_pair_diffs[pair_key] = pair_results
        
    return ChainDiffReport(
        chain_id=chain_id,
        version_pair_diffs=version_pair_diffs,
        total_meaningful_diffs=total_meaningful,
        suppressed_layout_diffs=suppressed_layout,
        high_priority_numeric_diffs=high_priority_numeric
    )

from correction_tracker.schema import TrackRequest, CorrectionTrackingReport
from correction_tracker.tracker import generate_report

@app.post("/corrections/track", response_model=CorrectionTrackingReport)
def track_corrections_endpoint(request: TrackRequest):
    if not request.normalized_chain:
        raise HTTPException(status_code=400, detail="Document chain cannot be empty.")
    
    report = generate_report(request.corrections, request.normalized_chain)
    return report

from confidence_engine.schema import ConfidenceEvaluateRequest, AuditConfidenceReport
from confidence_engine.integrator import integrate_and_evaluate

@app.post("/confidence/evaluate", response_model=AuditConfidenceReport)
def evaluate_confidence_endpoint(request: ConfidenceEvaluateRequest):
    return integrate_and_evaluate(request)

from comparator.schema import CompareRequest, CompetingFinalsReport
from comparator.engine import compare_finals

@app.post("/compare/competing-finals", response_model=CompetingFinalsReport)
def compare_competing_finals_endpoint(request: CompareRequest):
    report = compare_finals(request)
    return report

from trust_report.schema import ReportGenerationRequest
from trust_report.builder import build_trust_report
from trust_report.generators import generate_json, generate_markdown, generate_html, generate_pdf
from fastapi.responses import Response

@app.post("/report/generate")
def generate_trust_report_endpoint(request: ReportGenerationRequest, format: str = "json"):
    report = build_trust_report(request)
    
    if format == "markdown":
        md = generate_markdown(report)
        return Response(content=md, media_type="text/markdown")
    elif format == "html":
        html = generate_html(report)
        return Response(content=html, media_type="text/html")
    elif format == "pdf":
        pdf = generate_pdf(report)
        return Response(content=pdf, media_type="application/pdf")
    else:
        return report

from diff_engine.schema import ChainDiffRequest
from correction_tracker.schema import CorrectionInput
from trust_report.schema import UnifiedTrustReport
import uuid

from scoring.matrix_builder import generate_version_matrix
from layout_diff.engine import diff_layouts
from layout_extractors.docx_layout import extract_docx_layout
from layout_extractors.pdf_layout import extract_pdf_layout
from layout_extractors.epub_layout import extract_epub_layout
from layout_extractors.schema import LayoutModel
@app.post("/pipeline/run", response_model=UnifiedTrustReport)
async def run_pipeline_endpoint(
    files: List[UploadFile] = File(...),
    corrections_file: Optional[UploadFile] = File(None),
    x_user_id: str = Header(default="anonymous")
):
    corrections = []
    if corrections_file:
        corr_bytes = await corrections_file.read()
        if corr_bytes and corr_bytes.strip():
            try:
                corr_json = json.loads(corr_bytes.decode('utf-8'))
                raw_list = []
                if isinstance(corr_json, dict):
                    raw_list = corr_json.get("corrections") or corr_json.get("items") or corr_json.get("data") or []
                elif isinstance(corr_json, list):
                    raw_list = corr_json

                for idx, item in enumerate(raw_list):
                    if isinstance(item, dict):
                        corr_id = str(item.get("id") or f"C{idx+1}")
                        desc = str(item.get("description") or item.get("text") or item.get("target_text") or f"Correction {corr_id}")
                        target = str(item.get("target_text") or item.get("text") or item.get("target") or desc)
                        context = item.get("context_hint")
                        corrections.append(CorrectionInput(
                            id=corr_id,
                            description=desc,
                            target_text=target,
                            context_hint=str(context) if context else None
                        ))
                    elif isinstance(item, str):
                        corrections.append(CorrectionInput(
                            id=f"C{idx+1}",
                            description=item,
                            target_text=item
                        ))
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="The uploaded corrections_list.json is empty or invalid JSON.")
            except Exception as e:
                print(f"Error parsing corrections_file: {e}")
    
    chain = []
    layout_chain = []
    
    for file in files:
        ext = file.filename.split('.')[-1].upper()
        if ext == 'INDD' or file.filename.lower().endswith('.indd'):
            raise HTTPException(400, "Raw .indd files are not supported. Use .idml")
            
        extractor = None
        if ext == 'DOCX':
            extractor = DocxExtractor()
        elif ext == 'PDF':
            extractor = PdfExtractor()
        elif ext == 'IDML':
            extractor = InddExtractor()
        else:
            extractor = DocxExtractor()
            
        file_bytes = await file.read()
        raw_blocks, warnings = extractor.extract(file_bytes, file.filename)
        norm_blocks = run_normalization_pipeline(raw_blocks)
        doc = DocumentModel(version_id=file.filename, blocks=norm_blocks, extraction_warnings=warnings)
        chain.append(doc)
        
        layout_model = None
        if ext == 'DOCX':
            layout_model = extract_docx_layout(file_bytes, file.filename)
        elif ext == 'PDF':
            layout_model = extract_pdf_layout(file_bytes, file.filename)
        elif ext in ['EPUB', 'IDML']:
            layout_model = extract_epub_layout(file_bytes, file.filename)
        else:
            layout_model = extract_epub_layout(file_bytes, file.filename)
        layout_chain.append(layout_model)
        
    competing_b = None
    if len(chain) > 1 and "Candidate_B" in chain[-1].version_id:
        competing_b = chain.pop()
        
    diff_req = ChainDiffRequest(documents=chain)
    diff_report = diff_chain(diff_req)
    
    corr_report = generate_report(corrections, chain)
    
    conf_req = ConfidenceEvaluateRequest(
        diff_report=diff_report,
        correction_report=corr_report,
        document_chain=chain
    )
    conf_report = integrate_and_evaluate(conf_req)
    
    comp_report = None
    if competing_b:
        baseline = chain[-2]
        cand_a = chain[-1]
        comp_req = CompareRequest(
            candidate_a=cand_a,
            candidate_b=competing_b,
            baseline_document=baseline,
            corrections_report=corr_report
        )
        comp_report = compare_finals(comp_req)
        
    rep_req = ReportGenerationRequest(
        document_chain=chain + ([competing_b] if competing_b else []),
        diff_report=diff_report,
        correction_report=corr_report,
        confidence_report=conf_report,
        comparator_report=comp_report,
        version_matrix_report=generate_version_matrix(chain, corr_report),
        layout_diff_report=diff_layouts(layout_chain)
    )
    report = build_trust_report(rep_req)
    save_report(report.report_id, x_user_id, json.loads(report.json()))
    return report

def verify_owner(report_id: str, x_user_id: str = Header(default="anonymous")) -> dict:
    report_row = get_report(report_id)
    if not report_row or report_row["owner_id"] != x_user_id:
        raise HTTPException(status_code=403, detail="Forbidden / Report not found")
    return report_row["data"]

@app.post("/reports/{report_id}/assistant/brief")
async def assistant_brief(report_id: str, report_data: dict = Depends(verify_owner), x_user_id: str = Header(default="anonymous")):
    try:
        check_rate_limit(x_user_id, report_id)
    except Exception as e:
        raise HTTPException(status_code=429, detail=str(e))
        
    history = []
    
    def event_stream():
        full_content = ""
        try:
            for chunk in generate_chat_response(report_data, history, new_message=None):
                full_content += chunk
                yield f"data: {json.dumps({'content': chunk})}\n\n"
            save_chat_message(report_id, "assistant", full_content)
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            
    return StreamingResponse(event_stream(), media_type="text/event-stream")

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]]

@app.post("/reports/{report_id}/assistant/chat")
async def assistant_chat(report_id: str, req: ChatRequest, report_data: dict = Depends(verify_owner), x_user_id: str = Header(default="anonymous")):
    try:
        check_rate_limit(x_user_id, report_id)
    except Exception as e:
        raise HTTPException(status_code=429, detail=str(e))
        
    save_chat_message(report_id, "user", req.message)
    
    def event_stream():
        full_content = ""
        try:
            for chunk in generate_chat_response(report_data, req.history, req.message):
                full_content += chunk
                yield f"data: {json.dumps({'content': chunk})}\n\n"
            save_chat_message(report_id, "assistant", full_content)
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            
    return StreamingResponse(event_stream(), media_type="text/event-stream")

@app.get("/reports/{report_id}/assistant/history")
async def assistant_history(report_id: str, report_data: dict = Depends(verify_owner)):
    return get_chat_history(report_id)

@app.post("/reports/{report_id}/export/pdf")
async def export_pdf_endpoint(report_id: str, report: UnifiedTrustReport):
    from trust_report.generators.pdf_exporter import generate_pdf
    import traceback
    try:
        pdf_bytes = generate_pdf(report)
        response = Response(content=pdf_bytes, media_type="application/pdf")
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        return response
    except Exception as e:
        print("PDF EXPORT ERROR:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reports/{report_id}/export/html")
async def export_html_endpoint(report_id: str, report: UnifiedTrustReport):
    from trust_report.generators.html_generator import generate_html
    try:
        html_str = generate_html(report)
        response = Response(content=html_str, media_type="text/html")
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
