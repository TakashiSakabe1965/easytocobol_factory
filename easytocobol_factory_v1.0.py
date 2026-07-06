"""
EASY to COBOL Migration Factory

Version:
    V1.0.0 Baseline

Base:
    V27.51

Adopted capabilities:
    - FDREAD reinforcement
    - NOOF elimination
    - EXIT elimination policy
    - ESCAPEZERO support
    - GROUP definition preservation
    - ORPHAN FILE detection
    - REDEFINES clone protection
    - Unique paragraph name handling
    - IBM fixed-format 72-column safety
    - TXT output standardization

Not adopted in source:
    - Development history display
    - Stage Trace display
    - Development-only comments
    - Embedded version history
    - Default LRECL assumptions
    - Unnecessary screen explanations

Release history:
    Managed in CHANGELOG.md, not embedded in this source file.
"""

from __future__ import annotations

APP_VERSION = "V1.0.0-BASELINE-20260706"
V1_0_POLICY_NO_BARE_EXIT = True

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
AISIN EASY to COBOL Migration Factory 2026
V27.51.0-REDEFCLONE-UNIQUEPARA-COMMENTWRAP-IBMSAFE-20260706

方針:
- 既存フローを壊さないADDONLY版。
- DEFAULT_MODEL は gemini-2.5-flash 固定。Pro優先・Proフォールバックは行わない。
- Stage1: Gemini 2.5 Flashで構造解析する。Python解析フォールバックは行わない。
- Stage2: Gemini 2.5 FlashでCOBOL生成する。429時のローカルCOBOL生成フォールバックは禁止する。
- Compileは最大2回: 初回 + Gemini修復後1回。Compile後60秒待ちは廃止し即Repairする。
- 429時およびコンパイルエラー時はエラーログ全文を画面・履歴に出さない。free_tier_requests検出時は簡潔に停止する。
- Python静的補正はコンパイル阻害要因だけを対象にし、業務ロジックは触らない。
- GUIボタン表記は「COBOLMigration実行」。
- WORKING-STORAGE SECTION未定義変数防止とPROCEDURE DIVISION省略防止を強化。
- UIの処理履歴は残し、内部実装コメントは表示しない。
- CALL USINGの引数名・リテラルの保持をさらに強化。
- Gemini HTTP 503 / 500 / 502 / 504 の一時混雑は最大5回まで自動リトライする。
- Repair開始前WAITは0秒固定。
- 429 RESOURCE_EXHAUSTED専用リトライはfree_tier_requests以外のみ60秒後に1回だけ実行する。
- Stage1/Stage2未完了時に「COBOL生成済み」と誤表示しない。
- APIキーは実行引数 gemini-api-key= / --gemini-api-key / --gemini-api-key= を最優先する。
- V27.19: V27.18のPython補正追加方針は採らず、Prompt Firstで制御する。
- V27.19: CALL USING引数名・WORKING-STORAGE名・レコード項目名をEASY名そのまま保持する。
- V27.19: OCCURS GROUP全体MOVE一律禁止方針はV27.37で廃止。EASY原文の代入粒度を保持する。
- V27.19: COBOLレベル番号001/005/010等を禁止し、01/05/10等のみ生成させる。
- V27.20: Stage2/Repairに出力前内部自己検証ゲートを追加し、Compile95%を狙う。
- V27.20: 自己検証は内部で実施し、回答にはCOBOLソースのみを出力させる。
- V27.21: static_cobol_cleanupへMarkdownエスケープ除去、PROCEDURE直後MAIN-START補完、トップレベルOPEN/CLOSE/GOBACKピリオド補完、診断強化を追加。
- V27.23: Compile後60秒待ち廃止、REDEFINES生成ルール強化、OPEN/CLOSE複数ファイル構文補正。
- V27.24: RecordMap→FD生成検証強化、FD/REDEFINES/OCCURS/OPEN-CLOSE静的検証、IBM固定形式出力検証を追加。
- V27.25: OPEN orphan clause検出＋自動補正、IBM固定形式の文字列リテラル継続行対応を追加。
- V27.26: DISPLAY CONSOLE→DISPLAY、SPECIAL-NAMES/CONSOLE IS SYSOUT削除、O1AREA等の全体エリア名保持を追加。
- V27.27: CALL USING解析でBY/CONTENT/REFERENCE/VALUEを除外、SECTION/PARAGRAPHラベル誤検知を抑止、GCC/MinGW環境エラー判定を強化。
- V27.28: REDEFINES対象とREDEFINES項目のレベル番号を同一化し、必要に応じて対象直後へ移動する。
- V27.29: IBM Enterprise COBOL向けにASSIGN DD名、COMP-3含有集団初期化、固定形式継続行/バリデータを厳格化。
- V27.30: STAGE TRACEを追加。EASY/RecordMap/Prompt/Stage1/Stage2の文字数、Gemini送信Payload bytes、出力文字数、503切り分け情報を処理履歴へ出力する。
- V27.32: IBM Fixed Format変換時の安全マージン確保として、Gemini Stage2/Repair Promptへ文字列リテラル40文字以下の絶対制約を追加。DISPLAY/CALL USING/VALUE/STRING句の長大リテラル生成を抑止する。
- V27.33: 業務フロー保持を強化。PERFORM UNTIL 1=2、EOF時GO TO、GO TO X-PROC、IF省略OR、LM内WKMM/FILLER順序崩れをPromptと自己診断で検出・抑止。IBM Fixed 73-80桁はデフォルト空白へ変更。
- V27.35: V27.33をベースに最終出力強制ガードを追加。CALL USING BY指定、HTML比較演算子、READ AT END GO TO、GO TO MAIN/LOOP、OPEN/CLOSE不足をPython側で検出し、最終診断NGへ反映する。
- V27.36: CBL自動付与を廃止しIBM_FIXED_ADD_CBL=Falseを既定化。HTML比較演算子の最終除去を強化し、IF WKMM \> / \< を残さない。EASYのOCCURS親GROUP代入とEOFループ保持をPrompt/診断へ追加。
- V27.37: OCCURS親GROUPを個別名で補正せず、EASY原文の代入粒度を汎用的に保持する方針へ修正。親GROUP→作業GROUPは親GROUP MOVE、子項目→子項目は子項目MOVEとして保持する。
- V27.38: GROUP MOVE保持に加え、GROUP定義の完全再現を追加。RecordMap上の親GROUP子項目をWORKING-STORAGE/FILE SECTION側のGROUP定義へ漏れなく反映し、MOVE SRC(I) TO DST の送受信GROUP構造不一致をPrompt/静的補正/Business Diffで検出する。
- V27.39: ORPHAN FILE検出を強化。FILE宣言が無くREAD/PUT/OPEN/CLOSEだけに現れるファイルもRecordMapへ取り込む。GROUP MOVE長不一致を検出し、長さ不一致時だけ子項目MOVEへ自動展開する。GROUP定義補完をFD/WORKING-STORAGE双方へ安全適用し、Business DiffへGROUP長検証を追加する。

- V27.40: COBOL全識別子の名前空間衝突検査を追加。SELECT/FD/DATA名とSECTION/PARAGRAPH名の衝突を汎用検出し、PROCEDURE側ラベルのみ安全リネームする。最終出力直前にHTML/Markdown比較演算子エスケープを再除去し、Compile前に識別子重複が残る場合はNG診断として停止する。
- V27.41: COBOLソース/修正指示ダウンロード時に処理履歴が消えないよう、st.session_state.historyを常時再描画する。再コンパイル時は既存履歴へ追記する。Compile #2でもgcc/GnuCOBOL環境エラーをENV扱いにし、IBM Fixed Format出力時にも最終HTML比較演算子除去を通す。
- V27.42: MOVE SPACE/SPACES/ALL SPACESの揺れをCOMP-3集団初期化補正対象に追加。REDEFINESされた全体エリアへのINITIALIZEを元レコードへのMOVE SPACESへ安全変換し、INITIALIZEを未定義識別子検出から除外。IBM Fixed継続行は7列目がハイフンの場合に8-11列目を強制空白化する。
- V27.43: V27.42をベースに、ローカルCOBOL生成デッドコードとPython Stage1ローカル解析を削除。Gemini専用フローを明確化し、画面/ZIP向け手修正メッセージを簡素化。最終出力直前のHTML/Markdown比較演算子残存と識別子衝突を汎用ゲートで再検査する。
- V27.44: HTML/Markdown比較演算子エスケープおよびバックスラッシュ比較演算子をFree/IBM Fixed/ZIP直前で完全除去する。RecordMap親子定義からWORKING-STORAGE側GROUPを完全再現し、IF/ELSE/END-IFのネスト表示を汎用整形する。
- V27.45: Windows/GnuCOBOL実行環境を安定化。compile_cobolでChocolatey GnuCOBOL/GCC PATHを明示的に引き継ぐ。INTOを予約語扱いにして未定義誤検知を除外。IBM Fixed Format検証で80桁物理行の末尾空白を削らない。
- V27.46: 画面下の不要説明文を削除。COBOLダウンロード拡張子をtxtへ統一。FD行のRECORD CONTAINS重複/不正配置とREAD xxx RECORDを汎用補正。ADD等のCOBOL動詞を未定義誤検知から除外。
- V27.48: FD句のピリオド終端安定化、裸EXIT削除、ELSE IF禁止/END-IF明示をPromptへ追加。危険な自動IF再構成は行わない。
- V27.49: V27.48をベースに、NOOF完全撲滅、ESCAPEZERO強化、FDREAD強化、EXIT系完全禁止を追加。
- V27.50: IBM実機安全性強化。LRECL真値同期、REDEFINES上書き汚染検出、段落名72桁安全化、処理履歴簡素化、I/O LRECLデフォルト廃止を追加。
- V27.51: REDEFINES上書き汚染のクローン退避、段落名短縮後の全識別子一意化、IBM固定形式コメント72桁ラップを追加。
"""
import hashlib
import html
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

APP_TITLE = "AISIN EASY to COBOL Migration Factory 2026"
DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
if DEFAULT_MODEL != "gemini-2.5-flash":
    DEFAULT_MODEL = "gemini-2.5-flash"
MODEL_CANDIDATES: List[str] = ["gemini-2.5-flash"]

# ADDONLY V27.20: Streamlit画面入力のAPIキーを最優先する。環境変数/起動引数の混乱をなくす。
RUNTIME_GEMINI_API_KEY_OVERRIDE = ""

DEFAULT_LRECL_TEXT = ""
# ADDONLY V27.31: IBM実機向け固定形式出力制御。
IBM_FIXED_CBL_LINE = os.environ.get("IBM_FIXED_CBL_LINE", "CBL XREF,MAP,NUM,NSYMBOL(NATIONAL)").strip()
IBM_FIXED_ADD_CBL = os.environ.get("IBM_FIXED_ADD_CBL", "0").strip().lower() not in {"0", "false", "no", "off"}
IBM_FIXED_SEQUENCE_MODE = os.environ.get("IBM_FIXED_SEQUENCE_MODE", "BLANK").strip().upper()  # BLANK / NUMBER
IBM_FIXED_SEQUENCE_STEP = int(os.environ.get("IBM_FIXED_SEQUENCE_STEP", "1000"))
# ADDONLY V27.32: IBM Fixed Format変換の安全マージン。Geminiへ40文字以下を強く指示する。
IBM_FIXED_LITERAL_SAFE_CHARS = int(os.environ.get("IBM_FIXED_LITERAL_SAFE_CHARS", "40"))
DEFAULT_MAX_COMPILE_REPAIR = 1
STAGE1_MAX_OUTPUT_TOKENS = int(os.environ.get("GEMINI_STAGE1_MAX_OUTPUT_TOKENS", "8192"))
STAGE2_MAX_OUTPUT_TOKENS = int(os.environ.get("GEMINI_STAGE2_MAX_OUTPUT_TOKENS", "16384"))
REPAIR_MAX_OUTPUT_TOKENS = int(os.environ.get("GEMINI_REPAIR_MAX_OUTPUT_TOKENS", "16384"))
GEMINI_RETRY_ATTEMPTS = int(os.environ.get("GEMINI_RETRY_ATTEMPTS", "5"))
GEMINI_TIMEOUT_SECONDS = int(os.environ.get("GEMINI_TIMEOUT_SECONDS", "180"))
GEMINI_TRANSIENT_RETRY_BASE_SECONDS = float(os.environ.get("GEMINI_TRANSIENT_RETRY_BASE_SECONDS", "3.0"))
GEMINI_TRANSIENT_RETRY_MAX_SECONDS = float(os.environ.get("GEMINI_TRANSIENT_RETRY_MAX_SECONDS", "60.0"))
GEMINI_TRANSIENT_RETRY_SCHEDULE_SECONDS = [float(x.strip()) for x in os.environ.get("GEMINI_TRANSIENT_RETRY_SCHEDULE_SECONDS", "3,10,20,30,60").split(",") if x.strip()]
# ADDONLY V27.4: Repair開始前のAPIクールダウン。Compile NG時のみ待つため通常成功時は遅くならない。
REPAIR_INITIAL_WAIT_SECONDS = int(os.environ.get("REPAIR_INITIAL_WAIT_SECONDS", "0"))
# ADDONLY V27.10: Compile NG後はGemini Repair前に60秒だけ待つ。リトライは1回のみ。
COMPILE_RETRY_WAIT_SECONDS = int(os.environ.get("COMPILE_RETRY_WAIT_SECONDS", "0"))
# ADDONLY V27.4: 429 RESOURCE_EXHAUSTED専用リトライ間隔。5xxの一時混雑リトライとは分離する。
GEMINI_429_RETRY_ATTEMPTS = int(os.environ.get("GEMINI_429_RETRY_ATTEMPTS", "2"))
GEMINI_429_RETRY_SCHEDULE_SECONDS = [float(x.strip()) for x in os.environ.get("GEMINI_429_RETRY_SCHEDULE_SECONDS", "60").split(",") if x.strip()]
# ADDONLY V27.6: 429/5xxのHTTPヘッダとレスポンス本文を診断ログへ出すための上限。
GEMINI_HTTP_DEBUG_BODY_CHARS = int(os.environ.get("GEMINI_HTTP_DEBUG_BODY_CHARS", "1000"))
GEMINI_HTTP_DEBUG_HEADER_CHARS = int(os.environ.get("GEMINI_HTTP_DEBUG_HEADER_CHARS", "0"))
DEFAULT_CACHE_DIR = ".gemini_easy_cobol_cache"
ENABLE_STAGE1_CACHE = False
ENABLE_STAGE2_CACHE = False
ENCODINGS = ("utf-8-sig", "utf-8", "cp932", "shift_jis", "euc_jp", "latin-1")
RESERVED = {
    "FILE", "INPUT", "OUTPUT", "READ", "WRITE", "REWRITE", "GET", "PUT", "PRINT", "OPEN", "CLOSE",
    "IF", "ELSE", "END", "END-IF", "PERFORM", "MOVE", "COMPUTE", "CALL", "DISPLAY", "STOP", "RUN",
    "JOB", "PROC", "END-PROC", "START", "FINISH", "DO", "RETURN", "EXIT", "FD", "SELECT", "ASSIGN",
    "TO", "FROM", "INTO", "GIVING", "USING", "ADD", "SUBTRACT", "MULTIPLY", "DIVIDE", "BY", "CONTENT", "REFERENCE", "AND", "OR", "NOT", "THEN", "UNTIL", "VALUE",
    "RESET", "EVALUATE", "WHEN", "SEARCH", "STRING", "UNSTRING", "DELETE", "OF", "IN", "AS", "IS", "ARE",
    "PIC", "PICTURE", "REDEFINES", "OCCURS", "TIMES", "SECTION", "DIVISION", "PROGRAM-ID", "WORKING-STORAGE",
    "DATA", "PROCEDURE", "ENVIRONMENT", "IDENTIFICATION", "FILE-CONTROL", "RECORD", "CONTAINS", "CHARACTERS",
    "TRUE", "FALSE", "SPACE", "SPACES", "ZERO", "ZEROS", "ZEROES", "DATE", "TIME"
}

@dataclass
class FieldSpec:
    name: str
    file_name: str = ""
    start_pos: int = 0
    length: int = 0
    type_code: str = ""
    occurs: int = 1
    parent: str = ""
    offset: str = ""
    raw: str = ""
    line_no: int = 0

@dataclass
class FileSpec:
    name: str
    direction: str = "UNKNOWN"
    fields: Dict[str, FieldSpec] = field(default_factory=dict)
    usage_lines: List[int] = field(default_factory=list)

@dataclass
class PreCheckResult:
    ok: bool
    errors: List[str]
    warnings: List[str]
    io_lrecl: Dict[str, int]
    files: Dict[str, FileSpec]
    record_map: Dict[str, Dict[str, Any]]

@dataclass
class CompileResult:
    ok: bool
    returncode: int
    stdout: str
    stderr: str
    command: str

@dataclass
class ConversionResult:
    ok: bool = False
    compile_ok: Optional[bool] = None
    api_limited: bool = False
    api_limited_message: str = ""
    used_cache_stage1: bool = False
    used_cache_stage2: bool = False
    cache_key_stage1: str = ""
    cache_key_stage2: str = ""
    model_used_stage1: str = ""
    model_used_stage2: str = ""
    model_used_repair: str = ""
    stage1_text: str = ""
    cobol_source: str = ""
    compile_stdout: str = ""
    compile_stderr: str = ""
    messages: List[str] = field(default_factory=list)
    precheck: Optional[PreCheckResult] = None
    compile_result: Optional[CompileResult] = None
    repair_compile_result: Optional[CompileResult] = None
    prompt_stage1: str = ""
    prompt_stage2: str = ""
    prompt_repair: str = ""
    business_ok: bool = False
    business_report: str = ""
    business_ok_count: int = 0
    business_ng_count: int = 0
    business_score: float = 0.0
    signature_ok: bool = False
    signature_report: str = ""
    signature_score: float = 0.0
    diagnostic_ok: bool = False
    diagnostic_report: str = ""

class GeminiRateLimitError(RuntimeError):
    def __init__(self, message: str, retry_after: str = "", body: str = "", model: str = ""):
        super().__init__(message)
        self.retry_after = retry_after
        self.body = body
        self.model = model

class GeminiTransientError(RuntimeError):
    def __init__(self, message: str, code: int = 503, retry_after: str = "", body: str = "", model: str = ""):
        super().__init__(message)
        self.code = code
        self.retry_after = retry_after
        self.body = body
        self.model = model

def ts() -> str:
    return time.strftime("%H:%M:%S")

def transient_retry_wait_seconds(attempt: int) -> float:
    """一時混雑(HTTP 5xx)向けの待機秒数。attemptは1始まり。"""
    if GEMINI_TRANSIENT_RETRY_SCHEDULE_SECONDS:
        idx = max(0, min(attempt - 1, len(GEMINI_TRANSIENT_RETRY_SCHEDULE_SECONDS) - 1))
        return min(GEMINI_TRANSIENT_RETRY_SCHEDULE_SECONDS[idx], GEMINI_TRANSIENT_RETRY_MAX_SECONDS)
    return min(GEMINI_TRANSIENT_RETRY_BASE_SECONDS * (2 ** max(0, attempt - 1)), GEMINI_TRANSIENT_RETRY_MAX_SECONDS)

def rate_limit_retry_wait_seconds(attempt: int) -> float:
    """429 RESOURCE_EXHAUSTED向けの待機秒数。attemptは1始まり。"""
    if GEMINI_429_RETRY_SCHEDULE_SECONDS:
        idx = max(0, min(attempt - 1, len(GEMINI_429_RETRY_SCHEDULE_SECONDS) - 1))
        return max(0.0, GEMINI_429_RETRY_SCHEDULE_SECONDS[idx])
    return min(3.0 * (2 ** max(0, attempt - 1)), 120.0)

def nl(text: str) -> str:
    return (text or "").replace("\r\n", "\n").replace("\r", "\n")

def decode_bytes(raw: bytes) -> str:
    for enc in ENCODINGS:
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode("utf-8", errors="replace")

def norm(x: Any) -> str:
    s = str(x or "").strip().upper().replace("'", "").replace('"', "").rstrip(".")
    s = s.replace("＿", "_").replace("－", "-")
    return re.sub(r"[^A-Z0-9_-]", "", s)

def safe_data_name(name: str, prefix: str = "D") -> str:
    s = norm(name).replace("_", "-")
    s = re.sub(r"-+", "-", s).strip("-") or prefix
    if s[0].isdigit():
        s = prefix + "-" + s
    if s in RESERVED:
        s = s + "-FLD"
    return s[:30]

# ADDONLY V27.31: JCL DDNAMEは最大8桁。ASSIGN TO側はDD名として厳格化する。
def safe_ddname(name: str, default: str = "DDNAME") -> str:
    """IBM JCL DDNAME用。A-Z/0-9のみ、先頭英字化、最大8文字。"""
    s = norm(name)
    s = re.sub(r"[^A-Z0-9]", "", s) or default
    if not s[0].isalpha():
        s = "D" + s
    if s in RESERVED:
        s = "D" + s
    return s[:8]

def safe_pid(name: str, default: str = "MIGRATED") -> str:
    s = Path(name or default).stem.upper().replace("_", "-")
    s = re.sub(r"[^A-Z0-9-]", "-", s)
    s = re.sub(r"-+", "-", s).strip("-") or default
    if s[0].isdigit():
        s = "P" + s
    if s in RESERVED:
        s = default
    return s[:30]

def program_id(easy: str, file_name: str) -> str:
    banned = {"START", "FINISH", "END", "INPUT", "OUTPUT", "FILE", "JOB", "PROC", "DUMMY", "SAMPLE", "TEST"}
    stem = safe_pid(file_name or "")
    if stem and stem not in banned and stem != "MIGRATED":
        return stem
    for line in nl(easy).splitlines():
        m = re.match(r"\s*PROGRAM\s+([A-Z0-9_.$#-]+)", line, re.I)
        if m:
            cand = safe_pid(m.group(1))
            if cand not in banned:
                return cand
    return safe_pid(file_name or "MIGRATED")

def strip_seq(line: str) -> str:
    return re.sub(r"\s+\d{6,8}\s*$", "", line.rstrip())

def remove_comment(line: str) -> str:
    s = strip_seq(line)
    if not s.strip() or s.strip().startswith(("*", "//", "#", "__")):
        return ""
    s = re.split(r"\s+\*\*", s, maxsplit=1)[0]
    s = re.split(r"\s+\*", s, maxsplit=1)[0]
    return s.rstrip(".").strip()

def tokenize(line: str) -> List[str]:
    x = line.replace(",", " ").replace(";", " ").replace("(", " ").replace(")", " ")
    x = x.replace("=", " = ").replace(":", " ")
    return [t for t in re.split(r"\s+", x.strip()) if t]

def parse_lrecl(text: str) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for p in (text or "").replace("\n", ",").replace("\r", ",").split(","):
        p = p.strip()
        if not p:
            continue
        m = re.match(r"([A-Za-z0-9_-]+)\s*=\s*(\d+)\s*$", p)
        if not m:
            raise ValueError("I/O定義形式が不正です。例: ")
        out[norm(m.group(1))] = int(m.group(2))
    if not out:
        raise ValueError("I/O定義が空です。例: ")
    return out

def ensure_file(files: Dict[str, FileSpec], name: str, direction: str = "UNKNOWN") -> FileSpec:
    n = norm(name) or "FILE1"
    if n not in files:
        files[n] = FileSpec(n, direction)
    elif files[n].direction == "UNKNOWN" and direction != "UNKNOWN":
        files[n].direction = direction
    return files[n]

def detect_files(line: str) -> List[Tuple[str, str]]:
    toks = tokenize(strip_seq(line).upper())
    out: List[Tuple[str, str]] = []
    for i, t in enumerate(toks):
        u = norm(t)
        if u in {"FILE", "%FILE"} and i + 1 < len(toks):
            out.append((norm(toks[i + 1]), "UNKNOWN"))
        elif u in {"INPUT", "OUTPUT"} and i + 1 < len(toks):
            nxt = toks[i + 1]
            if norm(nxt) in {"FILE", "FILES"} and i + 2 < len(toks):
                nxt = toks[i + 2]
            out.append((norm(nxt), "INPUT" if u == "INPUT" else "OUTPUT"))
        elif u in {"READ", "GET"} and i + 1 < len(toks):
            out.append((norm(toks[i + 1]), "INPUT"))
        elif u in {"WRITE", "PUT", "PRINT", "REWRITE"} and i + 1 < len(toks):
            out.append((norm(toks[i + 1]), "OUTPUT"))
        elif u == "OPEN" and i + 2 < len(toks):
            # ADDONLY V27.39: FILE宣言なしでも OPEN INPUT/OUTPUT file からORPHAN FILEを拾う。
            mode = norm(toks[i + 1])
            if mode in {"INPUT", "OUTPUT", "I-O", "EXTEND"}:
                d = "INPUT" if mode == "INPUT" else "OUTPUT" if mode in {"OUTPUT", "EXTEND"} else "UNKNOWN"
                j = i + 2
                while j < len(toks):
                    n = norm(toks[j])
                    if n in {"INPUT", "OUTPUT", "I-O", "EXTEND"}:
                        mode = n
                        d = "INPUT" if mode == "INPUT" else "OUTPUT" if mode in {"OUTPUT", "EXTEND"} else "UNKNOWN"
                        j += 1
                        continue
                    if n and n not in RESERVED and not n.isdigit():
                        out.append((n, d))
                    j += 1
        elif u == "CLOSE" and i + 1 < len(toks):
            # ADDONLY V27.39: CLOSEだけに現れるファイルもORPHAN FILE候補にする。
            for j in range(i + 1, len(toks)):
                n = norm(toks[j])
                if n and n not in RESERVED and not n.isdigit():
                    out.append((n, "UNKNOWN"))
    return [(n, d) for n, d in out if n and n not in RESERVED and not n.isdigit()]

def parse_field(line: str, current: str, no: int) -> Optional[FieldSpec]:
    if not current:
        return None
    clean = remove_comment(line)
    up = clean.upper()
    if not clean or "=" in up:
        return None
    toks = tokenize(up)
    if len(toks) < 3:
        return None
    name = norm(toks[0])
    if not name or name in RESERVED or name.isdigit():
        return None
    occ = 1
    mo = re.search(r"\bOCCURS\s+(\d+)\b", up)
    if mo:
        occ = int(mo.group(1))
    if len(toks) >= 4 and toks[1].isdigit() and toks[2].isdigit():
        return FieldSpec(name, current, int(toks[1]), int(toks[2]), norm(toks[3]), occ, "", "", strip_seq(line), no)
    if len(toks) >= 4 and not toks[1].isdigit():
        parent = norm(toks[1])
        off = ""
        length = 0
        typ = ""
        for i in range(2, min(len(toks), 10)):
            if toks[i].startswith("+"):
                off = toks[i]
                continue
            if toks[i].isdigit():
                length = int(toks[i])
                typ = norm(toks[i + 1]) if i + 1 < len(toks) else ""
                break
        if length:
            return FieldSpec(name, current, 0, length, typ, occ, parent, off, strip_seq(line), no)
    return None

def extract_files(easy: str) -> Dict[str, FileSpec]:
    files: Dict[str, FileSpec] = {}
    current = ""
    for no, line in enumerate(nl(easy).splitlines(), 1):
        for fname, d in detect_files(line):
            fs = ensure_file(files, fname, d)
            fs.usage_lines.append(no)
            current = fname
        f = parse_field(line, current, no)
        if f:
            ensure_file(files, current).fields[f.name] = f
    return files

def compute_record_map(files: Dict[str, FileSpec], io: Dict[str, int]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for fname in sorted(set(files) | set(io)):
        spec = files.get(fname, FileSpec(fname))
        rows: List[Dict[str, Any]] = []
        max_end = 0
        for f in sorted(spec.fields.values(), key=lambda x: ((x.start_pos or 10**9), x.line_no, x.name)):
            nested = f.start_pos <= 0
            occupied = f.length * max(1, f.occurs)
            start: Any = "" if nested else f.start_pos
            end: Any = "" if nested else f.start_pos + occupied - 1
            if not nested:
                max_end = max(max_end, int(end))
            rows.append({"field": f.name, "start_pos": start, "length": f.length, "type": f.type_code,
                         "occurs": f.occurs, "occupied_length": occupied, "end_pos": end,
                         "parent": f.parent, "offset": f.offset, "nested_detail": nested,
                         "raw": f.raw, "line_no": f.line_no})
        lrecl = io.get(fname, 0)
        diff = lrecl - max_end if lrecl else 0
        out[fname] = {"file": fname, "direction": spec.direction, "lrecl": lrecl, "field_count": len(rows),
                      "fields": rows, "max_end_pos": max_end, "diff_to_lrecl": diff,
                      "status": "OK" if diff == 0 else ("SHORT" if diff > 0 else "OVER")}
    return out

def run_precheck(easy: str, lrecl_in: str) -> PreCheckResult:
    try:
        io = parse_lrecl(lrecl_in)
    except Exception as e:
        return PreCheckResult(False, [str(e)], [], {}, {}, {})
    files = extract_files(easy)
    return PreCheckResult(True, [], [], io, files, compute_record_map(files, io))

def record_map_text(rmap: Dict[str, Dict[str, Any]]) -> str:
    lines: List[str] = []
    for fname, info in sorted((rmap or {}).items()):
        lines.append(f"FILE {fname} DIRECTION={info['direction']} LRECL={info['lrecl']} STATUS={info['status']}")
        lines.append(f"  FIELD_COUNT={info['field_count']} MAX_END_POS={info['max_end_pos']} DIFF_TO_LRECL={info['diff_to_lrecl']}")
        for f in info["fields"]:
            child = f" CHILD_OF={f['parent']} OFFSET={f['offset']}" if f.get("parent") else ""
            lines.append(f"  - {f['field']} start={f['start_pos']} length={f['length']} type={f['type']} occurs={f['occurs']} occupied={f['occupied_length']} end={f['end_pos']}{child} raw={f['raw']}")
        lines.append("")
    return "\n".join(lines).rstrip()

def cache_dir() -> Path:
    d = Path(os.environ.get("EASYCOBOL_CACHE_DIR", DEFAULT_CACHE_DIR))
    d.mkdir(parents=True, exist_ok=True)
    return d

def sha256_text(s: str) -> str:
    return hashlib.sha256((s or "").encode("utf-8", "replace")).hexdigest()

# ADDONLY V27.30: Gemini送信前後のサイズを処理履歴へ出すためのSTAGE TRACE。
def text_chars(text: str) -> int:
    """文字数を安全に返す。Noneは0扱い。"""
    return len(text or "")

def text_bytes(text: str) -> int:
    """UTF-8 byte数を安全に返す。Noneは0扱い。"""
    return len((text or "").encode("utf-8", "replace"))

def gemini_payload_bytes(prompt: str, purpose: str = "stage2") -> int:
    """Gemini generateContentへ実際に送るJSON payloadのUTF-8 byte数を概算ではなく同一構造で算出する。"""
    max_tokens = STAGE1_MAX_OUTPUT_TOKENS if purpose == "stage1" else (REPAIR_MAX_OUTPUT_TOKENS if purpose == "repair" else STAGE2_MAX_OUTPUT_TOKENS)
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt or ""}]}],
        "generationConfig": {"temperature": 0.0, "topP": 0.1, "maxOutputTokens": max_tokens},
    }
    return len(json.dumps(body, ensure_ascii=False).encode("utf-8"))

def stage_trace_line(**items: Any) -> str:
    """処理履歴へ出すための短い key=value 文字列を作る。"""
    return " ".join(f"{k}={v}" for k, v in items.items())

def stage_payload_503_hint(payload_bytes: int) -> str:
    """503時の切り分け用コメント。断定せず、Payload肥大の可能性だけを見える化する。"""
    if payload_bytes >= 120000:
        return f"Payload大(payload_bytes={payload_bytes})。Gemini側一時混雑に加え、巨大Prompt影響も疑ってください。"
    if payload_bytes >= 60000:
        return f"Payload中〜大(payload_bytes={payload_bytes})。再発時はStage1/Stage2入力圧縮を検討してください。"
    return f"Payload小〜中(payload_bytes={payload_bytes})。Gemini側一時混雑の可能性が高いです。"

def ibm_fixed_literal_safety_prompt() -> str:
    """ADDONLY V27.32: Stage2/Repairへ共通注入するIBM Fixed Format安全マージン制約。"""
    n = IBM_FIXED_LITERAL_SAFE_CHARS
    return f"""
【V27.32 IBM Fixed Format安全マージン / 文字列リテラル絶対制約】
IBM Fixed Format変換後は1-72桁がコード領域、73-80桁が識別番号領域である。
73桁目以降へ文字が漏れるとIBM実機コンパイル時に無視・欠落・構文エラーの原因になる。
そのため、Gemini出力時点で長大な文字列リテラルを作らない。

絶対ルール:
- DISPLAY文の文字列リテラルは1個あたり{n}文字以下にする。
- CALL USINGへ渡す文字列リテラルは1個あたり{n}文字以下にする。
- VALUE句の文字列リテラルは1個あたり{n}文字以下にする。
- STRING句へ渡す固定文字列リテラルも1個あたり{n}文字以下にする。
- 40文字を超える説明メッセージ、固定文言、エラー文言、デバッグ文言を1リテラルで生成してはならない。
- 長い文言が必要な場合は、複数のDISPLAY文、または複数の短いSTRING要素へ分割する。
- 分割しても業務ロジック、CALL引数順序、項目名、リテラルの意味を変えてはならない。

禁止例:
DISPLAY 'ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890123456789012345678901234567890'.

推奨例:
DISPLAY 'ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890'.
DISPLAY '12345678901234567890'.

固定形式変換後の72桁制限を常に意識し、安全マージンを残したCOBOLを出力すること。
""".strip()

def business_flow_safety_prompt() -> str:
    """ADDONLY V27.33: 業務フロー破壊パターンを汎用抑止する。"""
    return """
【V27.33 業務フロー保持 / 禁止パターン絶対制約】
以下はコンパイルが通っても業務ロジック破壊になるため、絶対に生成してはならない。

禁止:
- PERFORM UNTIL 1 = 2 のような無限ループ疑似構造を生成してはならない。
- READ ... AT END GO TO ... を生成してはならない。
- EOF処理を GO TO X-PROC / GO TO END-PROC / GO TO 終了段落へ変換してはならない。
- EOFフラグを削除してはならない。READ AT END は SET <EOF-88> TO TRUE を使う。
- CLOSE文の位置を変更してはならない。通常は処理ループ終了後に CLOSE し、その後に終了処理(X-PROC等)を呼ぶ。
- S-PROC、主処理、X-PROC等の呼出順序を入力EASYから変更してはならない。
- X-PROCをEOFジャンプ先として使ってはならない。
- IF A = '1' OR '2' OR '5' のように左辺を省略したOR条件を生成してはならない。
- IF条件のORは必ず各条件へ左辺を明示する。例: IF A = '1' OR A = '2' OR A = '5'。
- SASUB等のCALLが返す日付領域LMの内部レイアウトを勝手に並べ替えてはならない。
- LM配下に WKYYYY / WYYYY REDEFINES WKYYYY / FILLER / WKMM がある場合、この順序を保持する。WKMMをFILLERより前へ移動してはならない。
- コンパイル成功のためにEOFフラグ、READ段落、CLOSE段落、終了処理段落を統合・短縮してはならない。

推奨:
- READ前に必要な初回READを行い、PERFORM UNTIL <EOF-88> でループする。
- ループ末尾で次READを行い、AT END SET <EOF-88> TO TRUE とする。
- CLOSEはループを抜けた後に行う。
- その後、EASYに終了処理がある場合のみ X-PROC等をPERFORMする。
""".strip()

def detect_business_flow_risks(cobol: str) -> List[str]:
    """ADDONLY V27.33: コンパイルOKでも業務ロジック破壊になりやすい代表パターンを検出する。"""
    u = nl(cobol or "").upper()
    risks: List[str] = []
    if re.search(r"\bPERFORM\s+UNTIL\s+1\s*=\s*2\b", u):
        risks.append("PERFORM UNTIL 1 = 2 無限ループ疑似構造")
    if re.search(r"\bAT\s+END\b[\s\S]{0,120}\bGO\s+TO\b", u):
        risks.append("READ AT END GO TO によるEOFジャンプ")
    if re.search(r"\bGO\s+TO\s+[A-Z0-9_-]*(?:X-PROC|END-PROC|END)[A-Z0-9_-]*\b", u):
        risks.append("終了処理段落へのGO TO")
    if re.search(r"\bIF\s+[A-Z0-9_-]+\s+(?:IS\s+)?(?:EQUAL\s+TO|=)\s+['\"][^'\"]+['\"]\s+OR\s+['\"]", u):
        risks.append("IF OR条件で左辺省略")
    lm = re.search(r"\b(?:01|05)\s+LM\b([\s\S]{0,500}?)(?=\n\s*(?:01|05)\s+[A-Z0-9_-]+\b|\n\s*PROCEDURE\s+DIVISION\b|\Z)", u)
    if lm:
        body = lm.group(1)
        pos_wyyyy = body.find("WYYYY")
        pos_filler = body.find("FILLER")
        pos_wkmm = body.find("WKMM")
        if pos_wyyyy >= 0 and pos_filler >= 0 and pos_wkmm >= 0 and not (pos_wyyyy < pos_filler < pos_wkmm):
            risks.append("LM配下のWKYYYY/WYYYY/FILLER/WKMM順序崩れ")
    return risks

def repair_lm_layout_order(cobol: str) -> str:
    """ADDONLY V27.33: LM配下でWKMMとFILLERが逆転した代表ケースだけを安全に戻す。"""
    lines = nl(cobol).splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        if re.match(r"^\s*(?:01|05)\s+LM\b", lines[i], re.I):
            block = [lines[i]]
            i += 1
            while i < len(lines) and not re.match(r"^\s*01\s+[A-Z0-9_-]+\b|^\s*PROCEDURE\s+DIVISION\b", lines[i], re.I):
                block.append(lines[i]); i += 1
            idx_wkmm = next((n for n, x in enumerate(block) if re.search(r"\bWKMM\b", x, re.I)), -1)
            idx_filler_after = next((n for n, x in enumerate(block) if n > max(idx_wkmm, -1) and re.search(r"\bFILLER\b", x, re.I)), -1)
            idx_wyyyy = next((n for n, x in enumerate(block) if re.search(r"\bWYYYY\b", x, re.I)), -1)
            if idx_wyyyy >= 0 and idx_wkmm >= 0 and idx_filler_after >= 0 and idx_wyyyy < idx_wkmm < idx_filler_after:
                filler_line = block.pop(idx_filler_after)
                block.insert(idx_wyyyy + 1, filler_line)
            out.extend(block)
            continue
        out.append(lines[i]); i += 1
    return "\n".join(out) + "\n"

def normalize_compare_escapes(text: str) -> str:
    """V27.49: HTML/Markdown/数値実体/バックスラッシュ由来の比較演算子エスケープを完全除去する。"""
    s = str(text or "")
    replacements = {
        "&lt;=": "<=", "&gt;=": ">=", "&lt;": "<", "&gt;": ">",
        "&amp;lt;=": "<=", "&amp;gt;=": ">=", "&amp;lt;": "<", "&amp;gt;": ">",
        "amp;lt;=": "<=", "amp;gt;=": ">=", "amp;lt;": "<", "amp;gt;": ">",
        "&#60;=": "<=", "&#62;=": ">=", "&#60;": "<", "&#62;": ">",
        "&#x3c;=": "<=", "&#x3e;=": ">=", "&#x3c;": "<", "&#x3e;": ">",
        "&#X3C;=": "<=", "&#X3E;=": ">=", "&#X3C;": "<", "&#X3E;": ">",
        "\\&lt;=": "<=", "\\&gt;=": ">=", "\\&lt;": "<", "\\&gt;": ">",
        "\\<=": "<=", "\\>=": ">=", "\\<": "<", "\\>": ">",
        "＜=": "<=", "＞=": ">=", "＜": "<", "＞": ">",
    }
    prev = None
    while prev != s:
        prev = s
        s = html.unescape(s)
        for old, new in replacements.items():
            s = s.replace(old, new)
        s = re.sub(r"\\(?=[<>])", "", s)
    return s


def has_compare_escape_leak_v2744(text: str) -> bool:
    """V27.49: 比較演算子系エスケープ残存を厳格検出する。"""
    s = str(text or "")
    return bool(
        re.search(r"\\[<>]", s)
        or re.search(r"&(?:amp;)*(?:lt|gt);", s, re.I)
        or re.search(r"amp;(?:lt|gt);", s, re.I)
        or re.search(r"&#(?:60|62);", s, re.I)
        or re.search(r"&#x(?:3c|3e);", s, re.I)
        or re.search(r"[＜＞]", s)
    )


def _collect_call_statement_lines(lines: List[str], start_idx: int) -> Tuple[List[str], int]:
    buf: List[str] = []
    i = start_idx
    while i < len(lines):
        buf.append(lines[i])
        if lines[i].rstrip().endswith("."):
            break
        i += 1
    return buf, i

def _rewrite_call_using_statement(stmt_lines: List[str]) -> List[str]:
    """ADDONLY V27.35: CALL USINGの裸引数をBY REFERENCE/BY CONTENT付きへ正規化する。"""
    if not stmt_lines:
        return stmt_lines
    text = "\n".join(x.rstrip() for x in stmt_lines)
    if not re.search(r"\bCALL\b", text, re.I) or not re.search(r"\bUSING\b", text, re.I):
        return stmt_lines
    m = re.search(r"^(\s*)CALL\s+(['\"][^'\"]+['\"]|[A-Z0-9_-]+)\s+USING\s+(.*?)(\.)?\s*$", text, re.I | re.S)
    if not m:
        return stmt_lines
    indent, call_name, rest = m.group(1), m.group(2), m.group(3)
    rest = normalize_compare_escapes(rest.replace("\n", " "))
    rest = re.sub(r"\s+", " ", rest).strip().rstrip(".")
    token_pat = re.compile(r"\bBY\s+(CONTENT|REFERENCE|VALUE)\s+('[^']*'|\"[^\"]*\"|[A-Z0-9_-]+)|('[^']*'|\"[^\"]*\"|[A-Z0-9_-]+)", re.I)
    args: List[Tuple[str, str]] = []
    for tm in token_pat.finditer(rest):
        if tm.group(1):
            mode = tm.group(1).upper(); arg = tm.group(2)
        else:
            arg = tm.group(3); mode = "CONTENT" if (arg.startswith("'") or arg.startswith('"')) else "REFERENCE"
        if arg.upper() in {"BY", "CONTENT", "REFERENCE", "VALUE", "USING"}:
            continue
        args.append((mode, arg))
    if not args:
        return stmt_lines
    out = [f"{indent}CALL {call_name} USING"]
    cont = indent + "    "
    for i, (mode, arg) in enumerate(args):
        out.append(f"{cont}BY {mode} {arg}{'.' if i == len(args) - 1 else ''}")
    return out

def repair_call_using_by_reference(cobol: str) -> str:
    """ADDONLY V27.35: CALL USINGの改行崩れとBY指定欠落を静的補正する。"""
    lines = nl(cobol).splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        if re.search(r"\bCALL\b", lines[i], re.I) and re.search(r"\bUSING\b", lines[i], re.I):
            stmt, end_i = _collect_call_statement_lines(lines, i)
            out.extend(_rewrite_call_using_statement(stmt))
            i = end_i + 1
            continue
        out.append(lines[i].rstrip()); i += 1
    return "\n".join(out) + "\n"

def validate_ibm_call_using(cobol: str) -> Tuple[bool, str]:
    """ADDONLY V27.35: IBM Enterprise COBOL向けCALL USING構文バリデータ。"""
    lines = ["IBM CALL USING検証 V27.35"]
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    src = nl(cobol or "")
    blocks = list(re.finditer(r"\bCALL\b[\s\S]*?\.", src, re.I))
    if not blocks:
        add("OK", "CALLなし")
    for idx, m in enumerate(blocks, 1):
        block = m.group(0)
        if not re.search(r"\bUSING\b", block, re.I):
            add("OK", f"CALL#{idx}: USINGなし")
            continue
        add("OK" if re.search(r"\bBY\s+(CONTENT|REFERENCE|VALUE)\b", block, re.I) else "NG", f"CALL#{idx}: BY指定あり")
        after_using = False
        for no, line in enumerate(block.splitlines(), 1):
            t = line.strip().rstrip(".")
            if re.search(r"\bUSING\b", t, re.I):
                after_using = True
                continue
            if after_using and t and re.fullmatch(r"[A-Z0-9_-]+", t, re.I):
                add("NG", f"CALL#{idx}: 裸引数行 line={no} text={t}")
        add("OK", f"CALL#{idx}: 検査完了")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def validate_required_open_close(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.35: READ/WRITE対象ファイルにOPEN/CLOSEがあるか検証する。"""
    lines = ["OPEN/CLOSE必須検証 V27.35"]
    ok = ng = 0
    cu = (cobol or "").upper()
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    for fname, info in sorted((pre.record_map or {}).items()):
        base = norm(fname)
        cob = norm(_recordmap_file_cobol_name(fname))
        names = sorted({base, cob, base + "-FILE", cob + "-FILE"})
        used_read = any(re.search(r"\bREAD\s+" + re.escape(n) + r"\b", cu) for n in names)
        used_write = any(re.search(r"\bWRITE\s+" + re.escape(n) + r"(?:-RECORD|-REC)?\b", cu) for n in names)
        if used_read:
            has_open = any(re.search(r"\bOPEN\s+INPUT\b[\s\S]{0,120}\b" + re.escape(n) + r"\b", cu) for n in names)
            has_close = any(re.search(r"\bCLOSE\b[\s\S]{0,120}\b" + re.escape(n) + r"\b", cu) for n in names)
            add("OK" if has_open else "NG", f"READ対象OPEN INPUT file={fname}")
            add("OK" if has_close else "NG", f"READ対象CLOSE file={fname}")
        if used_write:
            has_open = any(re.search(r"\bOPEN\s+OUTPUT\b[\s\S]{0,120}\b" + re.escape(n) + r"\b", cu) for n in names)
            has_close = any(re.search(r"\bCLOSE\b[\s\S]{0,120}\b" + re.escape(n) + r"\b", cu) for n in names)
            add("OK" if has_open else "NG", f"WRITE対象OPEN OUTPUT file={fname}")
            add("OK" if has_close else "NG", f"WRITE対象CLOSE file={fname}")
    if ok + ng == 0:
        add("OK", "READ/WRITE対象なし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def detect_occurs_child_direct_move_risks(cobol: str) -> List[str]:
    """ADDONLY V27.37: 個別名では判定しない。代入粒度検証は business_logic_diff でEASY原文と照合して実施する。"""
    return []

def eof_loop_safety_risks(cobol: str) -> List[str]:
    """ADDONLY V27.36: EOFループの形を安全側で診断する。"""
    u = nl(cobol or "").upper()
    risks: List[str] = []
    if re.search(r"\bREAD\s+[A-Z0-9_-]+\b", u) and not re.search(r"\bPERFORM\s+UNTIL\s+[A-Z0-9_-]*EOF[A-Z0-9_-]*\b", u):
        risks.append("READありだがPERFORM UNTIL EOF条件がない")
    if re.search(r"\bPERFORM\s+UNTIL\s+WS-IN1-EOF\b", u):
        if not re.search(r"\bAT\s+END\s+SET\s+WS-IN1-EOF\s+TO\s+TRUE\b", u):
            risks.append("PERFORM UNTIL WS-IN1-EOFだがAT END SET WS-IN1-EOF TO TRUEがない")
    return risks

def final_business_guard(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.36: 最終出力直前/診断用の強制バリデータ。"""
    lines = ["FINAL BUSINESS GUARD V27.36"]
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    raw = cobol or ""
    normed = normalize_compare_escapes(raw)
    leaks = detect_markdown_escape_leak(normed)
    if re.search(r"\\[<>]", raw):
        leaks.append("比較演算子バックスラッシュエスケープが残っています")
    add("OK" if not leaks else "NG", "HTML/Markdown比較演算子エスケープなし" + (" " + ";".join(leaks) if leaks else ""))
    risks = detect_business_flow_risks(normed)
    if re.search(r"\bGO\s+TO\s+[A-Z0-9_-]*(MAIN|LOOP)[A-Z0-9_-]*\b", normed, re.I):
        risks.append("GO TO MAIN/LOOP")
    risks.extend(eof_loop_safety_risks(normed))
    risks.extend(detect_occurs_child_direct_move_risks(normed))
    add("OK" if not risks else "NG", "業務フロー危険パターンなし" + (" 検出=" + ";".join(risks) if risks else ""))
    call_ok, call_rep = validate_ibm_call_using(normed)
    add("OK" if call_ok else "NG", "CALL USING IBM構文OK" + (" NGあり" if not call_ok else ""))
    oc_ok, oc_rep = validate_required_open_close(normed, pre)
    add("OK" if oc_ok else "NG", "READ/WRITE対象OPEN/CLOSE OK" + (" NGあり" if not oc_ok else ""))
    lines.append("\n" + call_rep.rstrip())
    lines.append("\n" + oc_rep.rstrip())
    lines.append(f"\nSUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def cache_key(kind: str, easy: str, pid: str, pre: PreCheckResult, model: str, prompt: str) -> str:
    payload = json.dumps({"kind": kind, "version": APP_VERSION, "model": model, "pid": pid,
                          "easy_sha256": sha256_text(easy),
                          "recordmap_sha256": sha256_text(record_map_text(pre.record_map)),
                          "prompt_sha256": sha256_text(prompt), "lrecl": pre.io_lrecl},
                         ensure_ascii=False, sort_keys=True)
    return sha256_text(payload)

def cache_path(key: str, suffix: str) -> Path:
    return cache_dir() / f"{key}{suffix}"

def load_cache(key: str, suffix: str) -> Optional[str]:
    p = cache_path(key, suffix)
    if p.exists() and p.stat().st_size > 0:
        return p.read_text(encoding="utf-8", errors="replace")
    return None

def save_cache(key: str, suffix: str, text: str, meta: Dict[str, Any]) -> None:
    cache_path(key, suffix).write_text(text or "", encoding="utf-8", newline="\n")
    cache_path(key, ".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

def extract_text_from_gemini_response(data: Dict[str, Any]) -> str:
    parts: List[str] = []
    for cand in data.get("candidates", []) or []:
        content = cand.get("content") or {}
        for part in content.get("parts", []) or []:
            if isinstance(part, dict) and part.get("text"):
                parts.append(str(part.get("text")))
    return "\n".join(parts).strip()

def _safe_http_headers_text(headers: Any) -> str:
    """HTTP応答ヘッダをログ用に文字列化する。APIキーはリクエストヘッダなのでここには含まれない想定。"""
    if headers is None:
        return ""
    try:
        items = []
        for k, v in headers.items():
            items.append(f"{k}: {v}")
        return "\n".join(items)[:GEMINI_HTTP_DEBUG_HEADER_CHARS]
    except Exception:
        try:
            return str(headers)[:GEMINI_HTTP_DEBUG_HEADER_CHARS]
        except Exception:
            return ""

def _compact_http_error_message(code: int, model: str, retry_after: str, headers_txt: str, body_txt: str) -> str:
    """429原因切り分け用に、HTTPヘッダとレスポンス本文を例外メッセージへ埋め込む。"""
    body_snip = (body_txt or "")[:GEMINI_HTTP_DEBUG_BODY_CHARS]
    header_snip = (headers_txt or "")[:GEMINI_HTTP_DEBUG_HEADER_CHARS]
    return (
        f"Gemini HTTP {code} model={model} retry_after={retry_after or '-'}\n"
        f"--- HTTP RESPONSE HEADERS ---\n{header_snip or '(none)'}\n"
        f"--- HTTP RESPONSE BODY ---\n{body_snip or '(empty)'}"
    )

def gemini_api_key_from_runtime() -> str:
    """ADDONLY V27.20: APIキー取得優先順位。
    1) Streamlit画面入力のAPIキー
    2) streamlit app args: gemini-api-key=xxxx / --gemini-api-key=xxxx / --gemini-api-key xxxx
    3) environment: GEMINI_API_KEY
    キー自体はログ出力しない。
    """
    global RUNTIME_GEMINI_API_KEY_OVERRIDE
    if str(RUNTIME_GEMINI_API_KEY_OVERRIDE or "").strip():
        return str(RUNTIME_GEMINI_API_KEY_OVERRIDE or "").strip().strip('"').strip("'")
    argv = list(sys.argv or [])
    for i, a in enumerate(argv):
        s = str(a or "").strip()
        if s.startswith("--gemini-api-key="):
            return s.split("=", 1)[1].strip().strip('"').strip("'")
        if s.startswith("gemini-api-key="):
            return s.split("=", 1)[1].strip().strip('"').strip("'")
        if s == "--gemini-api-key" and i + 1 < len(argv):
            return str(argv[i + 1] or "").strip().strip('"').strip("'")
        if s == "gemini-api-key" and i + 1 < len(argv):
            return str(argv[i + 1] or "").strip().strip('"').strip("'")
    return os.environ.get("GEMINI_API_KEY", "").strip()

def gemini_api_key_source_from_runtime() -> str:
    """V27.20: APIキーの取得元を表示するための診断用。キー値そのものは返さない。"""
    if str(RUNTIME_GEMINI_API_KEY_OVERRIDE or "").strip():
        return "UI(Streamlit APIキー入力)"
    argv = list(sys.argv or [])
    for i, a in enumerate(argv):
        s = str(a or "").strip()
        if s.startswith("--gemini-api-key="):
            return "ARG(--gemini-api-key=)"
        if s.startswith("gemini-api-key="):
            return "ARG(gemini-api-key=)"
        if s == "--gemini-api-key" and i + 1 < len(argv):
            return "ARG(--gemini-api-key value)"
        if s == "gemini-api-key" and i + 1 < len(argv):
            return "ARG(gemini-api-key value)"
    if os.environ.get("GEMINI_API_KEY", "").strip():
        return "ENV(GEMINI_API_KEY)"
    return "NONE"

def gemini_api_key_mask() -> str:
    k = gemini_api_key_from_runtime()
    if not k:
        return "未設定"
    if len(k) <= 14:
        return "設定済み"
    return k[:8] + "..." + k[-6:]

def gemini_429_reason(e: Exception) -> str:
    """V27.20: 429の理由だけを短く分類する。本文全文は出さない。"""
    body_l = (getattr(e, "body", "") or "").lower()
    msg_l = str(e).lower()
    if "generate_content_free_tier_requests" in body_l or "free_tier_requests" in msg_l:
        return "free_tier_requests。Free枠のクォータを叩いています。課金プロジェクト/APIキー紐付けを確認してください。"
    if "quota" in body_l or "quota" in msg_l:
        return "quota/rate limit。429のため制限に到達しています。"
    return "rate limit。429のため制限に到達しています。"

def _compact_gemini_error_for_user(code: int, model: str, body_txt: str) -> str:
    body_l = (body_txt or "").lower()
    if code == 429 and "generate_content_free_tier_requests" in body_l:
        return f"Gemini HTTP 429: free_tier_requests quota exceeded. 有料枠のAPIキー/課金プロジェクトが使われていない可能性があります。model={model}"
    if code == 429:
        return f"Gemini HTTP 429: quota/rate limit. model={model}"
    if code in (500, 502, 503, 504):
        return f"Gemini HTTP {code}: temporary unavailable. model={model}"
    return f"Gemini HTTP {code}. model={model}"

def _call_gemini_one_model(prompt: str, model: str, max_output_tokens: int) -> Tuple[str, str]:
    api_key = gemini_api_key_from_runtime()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY が未設定です。")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.0, "topP": 0.1, "maxOutputTokens": max_output_tokens}}
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8", "x-goog-api-key": api_key})
    try:
        with urllib.request.urlopen(req, timeout=GEMINI_TIMEOUT_SECONDS) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            txt = extract_text_from_gemini_response(data)
            if not txt:
                raise RuntimeError(f"Gemini応答からテキストを抽出できません。model={model}")
            return txt, model
    except urllib.error.HTTPError as e:
        body_txt = ""
        try:
            body_txt = e.read().decode("utf-8", errors="replace")
        except Exception:
            body_txt = ""
        retry_after = e.headers.get("Retry-After", "") if getattr(e, "headers", None) else ""
        headers_txt = _safe_http_headers_text(e.headers if getattr(e, "headers", None) else None)
        debug_msg = _compact_http_error_message(e.code, model, retry_after, headers_txt, body_txt)
        if e.code == 429:
            raise GeminiRateLimitError(_compact_gemini_error_for_user(e.code, model, body_txt), retry_after=retry_after, body=body_txt[:GEMINI_HTTP_DEBUG_BODY_CHARS], model=model)
        if e.code in (500, 502, 503, 504):
            raise GeminiTransientError(_compact_gemini_error_for_user(e.code, model, body_txt), code=e.code, retry_after=retry_after, body=body_txt[:GEMINI_HTTP_DEBUG_BODY_CHARS], model=model)
        raise RuntimeError(debug_msg)
    except urllib.error.URLError as e:
        raise RuntimeError(f"Gemini接続失敗 model={model}: {repr(e)}")

def call_gemini(prompt: str, purpose: str = "stage2", models: Optional[List[str]] = None, retry_logger: Optional[Callable[[str], None]] = None) -> Tuple[str, str, List[str]]:
    """ADDONLY V27.20: Gemini呼び出し。
    - 5xx一時混雑はGEMINI_RETRY_ATTEMPTS回までリトライ。
    - 429はfree_tier_requestsの場合は即停止。
    - 429のうちfree_tier_requests以外は、既定で60秒後に1回だけ再試行。
    - Proフォールバックは禁止。gemini-2.5-flashのみ。
    """
    model_list = models or MODEL_CANDIDATES
    max_tokens = STAGE1_MAX_OUTPUT_TOKENS if purpose == "stage1" else (REPAIR_MAX_OUTPUT_TOKENS if purpose == "repair" else STAGE2_MAX_OUTPUT_TOKENS)
    errors: List[str] = []
    last_rate: Optional[GeminiRateLimitError] = None
    last_transient: Optional[GeminiTransientError] = None
    transient_attempts = max(1, GEMINI_RETRY_ATTEMPTS)
    rate_attempts = max(1, GEMINI_429_RETRY_ATTEMPTS)

    for model in model_list:
        for attempt in range(1, transient_attempts + 1):
            try:
                txt, used = _call_gemini_one_model(prompt, model, max_tokens)
                errors.append(f"OK model={used} purpose={purpose}")
                return txt, used, errors
            except GeminiRateLimitError as e:
                last_rate = e
                one = str(e).replace("\n", " ")[:300]
                errors.append(one)
                body_l = (getattr(e, "body", "") or "").lower()
                msg_l = str(e).lower()
                # free tier quota is not helped by waiting; stop immediately so the user can verify paid project/key.
                if "generate_content_free_tier_requests" in body_l or "free_tier_requests" in msg_l:
                    break
                # V27.16: non-free-tier 429 gets one short retry by default: initial call + 60 sec retry.
                if attempt < rate_attempts:
                    wait_sec = rate_limit_retry_wait_seconds(attempt)
                    if retry_logger:
                        retry_logger(f"429 retry {attempt}/{rate_attempts - 1}")
                    if wait_sec > 0:
                        time.sleep(wait_sec)
                    continue
                break
            except GeminiTransientError as e:
                last_transient = e
                errors.append(str(e).replace("\n", " ")[:300])
                if attempt < transient_attempts:
                    wait_sec = transient_retry_wait_seconds(attempt)
                    if retry_logger:
                        retry_logger(f"temporary retry {attempt}/{transient_attempts - 1}")
                    if wait_sec > 0:
                        time.sleep(wait_sec)
                    continue
                break
    if last_rate:
        raise GeminiRateLimitError(" | ".join(errors), retry_after=last_rate.retry_after, body=last_rate.body, model=last_rate.model)
    if last_transient:
        raise GeminiTransientError(" | ".join(errors), code=last_transient.code, retry_after=last_transient.retry_after, body=last_transient.body, model=last_transient.model)
    raise RuntimeError("Gemini呼び出しに失敗しました: " + " | ".join(errors))

def clean_cobol(text: str) -> str:
    s = html.unescape(text or "")
    s = normalize_compare_escapes(s)
    s = s.replace("amp;gt;", ">").replace("amp;lt;", "<").replace("amp;amp;", "&")
    s = re.sub(r"^\s*```(?:cobol|COBOL)?\s*", "", s.strip(), flags=re.M)
    s = re.sub(r"\s*```\s*$", "", s.strip(), flags=re.M)
    m = re.search(r"IDENTIFICATION\s+DIVISION\s*\..*", s, re.I | re.S)
    if m:
        s = m.group(0)
    return "\n".join(x.rstrip() for x in nl(s).splitlines() if not x.strip().startswith("```" )).rstrip() + "\n"

def detect_markdown_escape_leak(cobol: str) -> List[str]:
    """ADDONLY V27.21: Gemini/Markdown由来のエスケープ残存を検出する。"""
    ng: List[str] = []
    patterns = [
        (r"\\<", "比較演算子エスケープ \\< が残っています"),
        (r"\\>", "比較演算子エスケープ \\> が残っています"),
        (r"\\\*", "アスタリスクエスケープ \\* が残っています"),
        (r"&lt;", "HTMLエスケープ &lt; が残っています"),
        (r"&gt;", "HTMLエスケープ &gt; が残っています"),
        (r"&amp;", "HTMLエスケープ &amp; が残っています"),
        (r"amp;lt;", "HTMLエスケープ amp;lt; が残っています"),
        (r"amp;gt;", "HTMLエスケープ amp;gt; が残っています"),
        (r"amp;amp;", "HTMLエスケープ amp;amp; が残っています"),
    ]
    for pat, msg in patterns:
        if re.search(pat, cobol or "", re.I):
            ng.append(msg)
    return ng


def ensure_procedure_entry_paragraph(s: str) -> str:
    """ADDONLY V27.21: PROCEDURE DIVISION直後に段落名がなければMAIN-START.を補完する。"""
    m = re.search(r"\bPROCEDURE\s+DIVISION(?:\s+USING\b[^.]*)?\s*\.", s or "", re.I)
    if not m:
        return s
    after = s[m.end():]
    first_code = ""
    for line in after.splitlines():
        t = line.strip()
        if not t:
            continue
        if t.startswith("*") or t.startswith("*>"):
            continue
        first_code = t
        break
    if not first_code:
        return s
    if re.match(r"^DECLARATIVES\b", first_code, re.I):
        return s
    if re.match(r"^[A-Z0-9_-]+\s*\.$", first_code, re.I):
        return s
    if re.match(r"^[A-Z0-9_-]+\s+SECTION\s*\.$", first_code, re.I):
        return s
    return s[:m.end()] + "\nMAIN-START." + s[m.end():]


def add_period_to_top_level_standalone_statements(s: str) -> str:
    """ADDONLY V27.21: PROCEDUREトップレベルのOPEN/CLOSE/GOBACKだけにピリオドを補完する。"""
    lines = nl(s).splitlines()
    out: List[str] = []
    in_proc = False
    depth = 0
    begin_words = re.compile(r"^\s*(IF|PERFORM\s+UNTIL|PERFORM\s+VARYING|READ|EVALUATE|SEARCH)\b", re.I)
    end_words = re.compile(r"^\s*(END-IF|END-PERFORM|END-READ|END-EVALUATE|END-SEARCH)\b", re.I)
    standalone = re.compile(r"^\s*(OPEN\s+[^.\n]+|CLOSE\s+[^.\n]+|GOBACK)\s*$", re.I)
    for line in lines:
        t = line.strip()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", line, re.I):
            in_proc = True
            out.append(line)
            continue
        if in_proc:
            if re.match(r"^\s*END\s+PROGRAM\b", t, re.I):
                in_proc = False
            if end_words.match(t):
                depth = max(0, depth - 1)
            if depth == 0 and standalone.match(t) and not t.endswith("."):
                line = re.sub(r"^(\s*)(OPEN\s+[^.\n]+|CLOSE\s+[^.\n]+|GOBACK)\s*$", r"\1\2.", line, flags=re.I)
                t = line.strip()
            if begin_words.match(t) and not re.search(r"\.\s*$", t):
                depth += 1
        out.append(line)
    return "\n".join(out)

def static_cobol_cleanup(cobol: str) -> str:
    s = clean_cobol(cobol)
    s = html.unescape(s)
    s = normalize_compare_escapes(s)
    s = s.replace("amp;gt;", ">").replace("amp;lt;", "<").replace("amp;amp;", "&")

    # ADDONLY V27.21: Markdown/LLM由来のバックスラッシュエスケープ除去。
    # 例: \<, \>, \*, \_, \- がCOBOLへ残るとcobc後段のC生成が崩れる。
    s = s.replace("\\>", ">")
    s = s.replace("\\<", "<")
    s = s.replace("\\*", "*")
    s = s.replace("\\_", "_")
    s = s.replace("\\-", "-")
    s = s.replace("\\&gt;", ">")
    s = s.replace("\\&lt;", "<")
    s = s.replace("\t", "    ")

    m = re.search(r"IDENTIFICATION\s+DIVISION\s*\.", s, re.I)
    if m and m.start() > 0:
        s = s[m.start():]

    s = re.sub(r"\bEND\s+IF\s*\.", "END-IF.", s, flags=re.I)
    s = re.sub(r"\bEND\s+READ\s*\.", "END-READ.", s, flags=re.I)
    s = re.sub(r"\bEND\s+PERFORM\s*\.", "END-PERFORM.", s, flags=re.I)
    s = re.sub(r"^\s*END[-\s]+WRITE\s*\.?\s*$", "", s, flags=re.I | re.M)
    s = re.sub(r"\bEND\s+WRITE\s*\.", "", s, flags=re.I)
    s = re.sub(r"(\bIF\b[^\n.]*)\s+THEN\b", r"\1", s, flags=re.I)
    s = re.sub(r"(\bWRITE\s+[A-Z0-9_-]+\s*)\n\s*END[-\s]+WRITE\s*\.?", r"\1.", s, flags=re.I)
    s = re.sub(r"\bMOVE\s+([A-Z0-9_-]+\s*\([^)]*\))\s+OF\s+[A-Z0-9_-]+\s+TO\s+", r"MOVE \1 TO ", s, flags=re.I)

    # ADDONLY V27.21: PROCEDURE直後の段落名補完とトップレベル終端ピリオド補完。
    s = ensure_procedure_entry_paragraph(s)
    s = add_period_to_top_level_standalone_statements(s)

    return "\n".join(nl(s).splitlines()).rstrip() + "\n"


def _is_ibm_area_a_line(t: str) -> bool:
    """ADDONLY V27.22: IBM Fixed FormatのA領域に置くべき見出し/宣言を判定する。"""
    if not t:
        return False
    u = t.upper().strip()
    if re.match(r"^(IDENTIFICATION|ENVIRONMENT|DATA|PROCEDURE)\s+DIVISION\.", u):
        return True
    if re.match(r"^[A-Z0-9_-]+\s+SECTION\.", u):
        return True
    if re.match(r"^[A-Z0-9_-]+\.", u) and not re.match(r"^(IF|MOVE|COMPUTE|PERFORM|READ|WRITE|OPEN|CLOSE|CALL|DISPLAY|SET|ADD|SUBTRACT|MULTIPLY|DIVIDE|EVALUATE|WHEN|ELSE|END-|GOBACK|STOP|CONTINUE)\b", u):
        return True
    if re.match(r"^(FD|SD)\s+", u):
        return True
    if re.match(r"^(01|77)\s+", u):
        return True
    return False


def _split_fixed_payload(payload: str, width: int = 61) -> List[str]:
    """ADDONLY V27.22: 72桁制限に向け、語境界で安全寄りに分割する。"""
    s = payload.rstrip()
    if len(s) <= width:
        return [s]
    out: List[str] = []
    cur = s
    while len(cur) > width:
        cut = cur.rfind(" ", 0, width + 1)
        if cut <= 0:
            cut = width
        out.append(cur[:cut].rstrip())
        cur = cur[cut:].lstrip()
    if cur:
        out.append(cur.rstrip())
    return out or [""]




def _find_first_quoted_literal_span(payload: str) -> Optional[Tuple[int, int, str]]:
    """ADDONLY V27.25: 1行内の最初の文字列リテラル範囲を返す。

    戻り値は (開始位置, 終了位置exclusive, quote文字)。COBOLの単純な '' / "" 連続引用符は同一リテラル内として扱う。
    """
    if not payload:
        return None
    i = 0
    while i < len(payload):
        ch = payload[i]
        if ch not in ("'", '"'):
            i += 1
            continue
        q = ch
        j = i + 1
        while j < len(payload):
            if payload[j] == q:
                if j + 1 < len(payload) and payload[j + 1] == q:
                    j += 2
                    continue
                return i, j + 1, q
            j += 1
        return None
    return None

def _format_fixed_payload_literal_safe(payload: str, prefix: str) -> List[str]:
    """ADDONLY V27.29: IBM Enterprise COBOL仕様寄りの文字列リテラル継続行分割。

    厳格ルール:
    - 通常行はA領域なら7スペース、B領域なら11スペースのprefixに従う。
    - 72桁を越える文字列リテラルは機械的に途中切断しない。
    - 継続行は1-6列目空白、7列目'-'、8-11列目完全空白、12列目から引用符を再開する。
    - 安全マージンとしてリテラル断片は最大35文字を目安にする。
    """
    payload = payload.rstrip()
    width = 72 - len(prefix)
    if len(payload) <= width:
        return [(prefix + payload)[:72]]

    span = _find_first_quoted_literal_span(payload)
    if not span:
        return [(prefix + part)[:72] for part in _split_fixed_payload(payload, width)]

    start, end, quote = span
    before = payload[:start + 1]
    literal_body = payload[start + 1:end - 1]
    after = payload[end - 1:]

    if len(literal_body) <= 30 and len(payload) <= width * 2:
        return [(prefix + part)[:72] for part in _split_fixed_payload(payload, width)]

    first_capacity = max(1, width - len(before))
    first_take = max(1, min(35, first_capacity, len(literal_body)))

    lines: List[str] = []
    lines.append((prefix + before + literal_body[:first_take])[:72])
    rest = literal_body[first_take:]

    # 1-6列目: 空白 / 7列目: '-' / 8-11列目: 空白 / 12列目: 引用符
    # len(cont_prefix)=11 なので、次に連結するquoteは必ず12列目に来る。
    cont_prefix = "      -    "
    cont_width = 72 - len(cont_prefix)
    closing_and_after = after

    while rest:
        final_need = 1 + len(rest) + len(closing_and_after)
        if final_need <= cont_width:
            lines.append((cont_prefix + quote + rest + closing_and_after)[:72])
            rest = ""
            break
        take = max(1, min(35, cont_width - 1, len(rest)))
        lines.append((cont_prefix + quote + rest[:take])[:72])
        rest = rest[take:]

    return lines

def _ibm_fixed_sequence(seq_no: int) -> str:
    """ADDONLY V27.31: 73-80桁目の識別番号領域を生成する。"""
    if IBM_FIXED_SEQUENCE_MODE == "BLANK":
        return " " * 8
    n = max(0, seq_no * max(1, IBM_FIXED_SEQUENCE_STEP))
    return f"{n:08d}"[-8:]

def _ibm_fixed_physical_line(code72: str, seq_no: int) -> str:
    """ADDONLY V27.31: 1-72桁をコード領域、73-80桁をシーケンス領域として確定する。"""
    code = (code72 or "").replace("\t", "    ")[:72].ljust(72)
    # ADDONLY V27.42: 継続行(7列目 '-')では8-11列目(A領域)を強制空白化して安全側へ寄せる。
    if len(code) >= 11 and code[6] == "-":
        code = code[:7] + "    " + code[11:]
    return code + _ibm_fixed_sequence(seq_no)

def _add_ibm_fixed_physical(out: List[str], code72: str) -> None:
    out.append(_ibm_fixed_physical_line(code72, len(out) + 1))

def cleanup_compare_escapes_preserve_physical_lines(text: str) -> str:
    """V27.45: IBM Fixedなどの物理行長を保持したまま比較演算子エスケープだけ除去する。"""
    out: List[str] = []
    for line in nl(text or "").splitlines():
        original_len = len(line)
        cleaned = normalize_compare_escapes(line)
        if len(cleaned) < original_len:
            cleaned = cleaned + (" " * (original_len - len(cleaned)))
        elif len(cleaned) > original_len:
            cleaned = cleaned[:original_len]
        out.append(cleaned)
    return "\n".join(out).rstrip("\n") + "\n"


def to_ibm_fixed_format(cobol: str) -> str:
    """V27.44: Free Format COBOLをIBM Enterprise COBOL固定形式へ写像する。

    - IBM Fixed出力直前にも比較演算子エスケープを完全除去する。
    - IFネスト整形後の相対インデントを可能な範囲で保持する。
    - 73桁以降へ文字を漏らさない。
    """
    s = finalize_cobol_v2751(static_cobol_cleanup(cobol))
    s = format_procedure_if_nesting_v2744(s)
    s = final_output_html_escape_cleanup(s)
    out: List[str] = []
    if IBM_FIXED_ADD_CBL and IBM_FIXED_CBL_LINE:
        _add_ibm_fixed_physical(out, IBM_FIXED_CBL_LINE[:72])
    for raw in nl(s).splitlines():
        expanded = raw.rstrip().replace("	", "    ")
        if not expanded.strip():
            continue
        stripped = expanded.strip()
        if stripped.startswith("*>") or stripped.startswith("*"):
            comment = stripped[2:].strip() if stripped.startswith("*>") else stripped[1:].strip()
            for cmt in wrap_fixed_comment_line_v2751(comment):
                _add_ibm_fixed_physical(out, cmt[:72])
            continue
        if _is_ibm_area_a_line(stripped):
            prefix = "       "
        else:
            leading = len(expanded) - len(expanded.lstrip(" "))
            # B領域の基本11桁に、Free Format側の相対インデントを安全範囲で反映する。
            prefix = "           " + (" " * min(max(0, leading), 24))
        fixed_lines = _format_fixed_payload_literal_safe(final_output_html_escape_cleanup(stripped).strip(), prefix)
        for fl in fixed_lines:
            clean = final_output_html_escape_cleanup(fl).rstrip()
            _add_ibm_fixed_physical(out, clean[:72])
    fixed = "\n".join(out).rstrip("\n") + "\n"
    fixed = cleanup_compare_escapes_preserve_physical_lines(fixed)
    fixed = finalize_fixed_comment_wrap_v2751(fixed)
    return fixed


def _recordmap_file_cobol_name(fname: str) -> str:
    """ADDONLY V27.31: RecordMap上のファイル名をIBM DDNAME互換の8桁名へ正規化する。"""
    return safe_ddname(fname or "FILE1")

def _recordmap_file_direction_map(pre: PreCheckResult) -> Dict[str, str]:
    """ADDONLY V27.24: OPEN/CLOSE補正用に、COBOL名/元名の双方で方向を引ける辞書を作る。"""
    mp: Dict[str, str] = {}
    for fname, info in sorted((pre.record_map or {}).items()):
        d = str(info.get("direction") or "UNKNOWN").upper()
        if d not in {"INPUT", "OUTPUT"}:
            continue
        for k in {norm(fname), norm(_recordmap_file_cobol_name(fname))}:
            if k:
                mp[k] = d
    return mp

def repair_open_close_multiple_files(cobol: str, pre: PreCheckResult) -> str:
    """ADDONLY V27.25: OPEN/CLOSE複数ファイル構文とOPEN orphan clauseを補正する。

    補正対象:
    - OPEN INPUT IN1 OUT1 のような入力/出力混在をRecordMap方向で分離する。
    - OPEN INPUT IN1. /      OUTPUT OUT1. のような orphan clause を OPEN OUTPUT OUT1. へ補正する。
    - CLOSE IN1 OUT1 を CLOSE IN1. / CLOSE OUT1. へ分離する。
    - 業務ロジックは変更せず、ファイルOPEN/CLOSE文の文法だけを整える。
    """
    direction = _recordmap_file_direction_map(pre)
    out: List[str] = []
    in_proc = False
    for line in nl(cobol).splitlines():
        raw = line.rstrip()
        t = raw.strip()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", raw, re.I):
            in_proc = True
        if re.match(r"^\s*END\s+PROGRAM\b", raw, re.I):
            in_proc = False
        # V27.25: orphan OPEN clause。直前OPENの継続崩れで OUTPUT OUT1. 等が単独行化したケース。
        m_orphan = re.match(r"^(\s*)(INPUT|OUTPUT|I-O|EXTEND)\s+(.+?)(\.)?\s*$", raw, re.I)
        if in_proc and m_orphan:
            indent, mode, rest = m_orphan.group(1), m_orphan.group(2).upper(), m_orphan.group(3)
            files = [x for x in re.split(r"\s+", rest.replace(",", " ").strip()) if x and x != "."]
            if files:
                out.append(f"{indent}OPEN {mode} {' '.join(files)}.")
                continue
        m = re.match(r"^(\s*)OPEN\s+(INPUT|OUTPUT|I-O|EXTEND)\s+(.+?)(\.)?\s*$", raw, re.I)
        if m:
            indent, mode, rest = m.group(1), m.group(2).upper(), m.group(3)
            files = [x for x in re.split(r"\s+", rest.replace(",", " ").strip()) if x and x != "."]
            grouped: Dict[str, List[str]] = {"INPUT": [], "OUTPUT": [], "I-O": [], "EXTEND": []}
            unknown: List[str] = []
            for f in files:
                d = direction.get(norm(f), mode) if direction else mode
                if d in grouped:
                    grouped[d].append(f)
                else:
                    unknown.append(f)
            emitted = False
            for d in ["INPUT", "OUTPUT", "I-O", "EXTEND"]:
                if grouped[d]:
                    out.append(f"{indent}OPEN {d} {' '.join(grouped[d])}.")
                    emitted = True
            if unknown:
                out.append(f"{indent}OPEN {mode} {' '.join(unknown)}.")
                emitted = True
            if emitted:
                continue
        m = re.match(r"^(\s*)CLOSE\s+(.+?)(\.)?\s*$", raw, re.I)
        if m:
            indent, rest = m.group(1), m.group(2)
            files = [x for x in re.split(r"\s+", rest.replace(",", " ").strip()) if x and x != "."]
            if len(files) > 1:
                for f in files:
                    out.append(f"{indent}CLOSE {f}.")
                continue
            if len(files) == 1 and not raw.strip().endswith("."):
                out.append(f"{indent}CLOSE {files[0]}.")
                continue
        out.append(raw)
    return "\n".join(out).rstrip() + "\n"

def enforce_fd_record_contains_from_recordmap(cobol: str, pre: PreCheckResult) -> str:
    """ADDONLY V27.24: FDのRECORD CONTAINSをRecordMap LRECLへ同期する。

    GeminiがFDを生成した後に、FD見出し直後のRECORD CONTAINS値だけをRecordMapに合わせる。
    項目構造や業務ロジックには触れない。
    """
    lrecl_by_file: Dict[str, int] = {}
    for fname, info in sorted((pre.record_map or {}).items()):
        lrecl = int(info.get("lrecl") or 0)
        if lrecl > 0:
            lrecl_by_file[norm(fname)] = lrecl
            lrecl_by_file[norm(_recordmap_file_cobol_name(fname))] = lrecl
    if not lrecl_by_file:
        return cobol
    lines = nl(cobol).splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(\s*)FD\s+([A-Z0-9_-]+)(.*)$", line, re.I)
        if not m:
            out.append(line); i += 1; continue
        indent, fdname, tail = m.group(1), m.group(2), m.group(3)
        lrecl = lrecl_by_file.get(norm(fdname), 0)
        out.append(line)
        i += 1
        if lrecl <= 0:
            continue
        # FDブロックの先頭数行だけを確認し、RECORD CONTAINSがなければ追加する。
        lookahead: List[str] = []
        j = i
        found = False
        while j < len(lines):
            t = lines[j].strip()
            if re.match(r"^(FD|SD)\s+", t, re.I) or re.match(r"^(WORKING-STORAGE|LOCAL-STORAGE|LINKAGE|PROCEDURE)\s+SECTION", t, re.I):
                break
            if re.search(r"\bRECORD\s+CONTAINS\b", t, re.I):
                lines[j] = re.sub(r"RECORD\s+CONTAINS\s+\d+\s+CHARACTERS", f"RECORD CONTAINS {lrecl} CHARACTERS", lines[j], flags=re.I)
                found = True
                break
            if re.match(r"^01\s+", t, re.I):
                break
            lookahead.append(lines[j])
            j += 1
        if not found:
            out.append(f"{indent}    RECORD CONTAINS {lrecl} CHARACTERS")
    return "\n".join(out).rstrip() + "\n"

def validate_recordmap_fd(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.24: RecordMap→FD生成の静的検証。"""
    cu = (cobol or "").upper()
    lines: List[str] = ["FD静的検証 V27.24"]
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    for fname, info in sorted((pre.record_map or {}).items()):
        lrecl = int(info.get("lrecl") or 0)
        cob_file = _recordmap_file_cobol_name(fname)
        fd_pat = r"\bFD\s+(?:" + re.escape(fname.upper()) + r"|" + re.escape(cob_file.upper()) + r")\b"
        add("OK" if re.search(fd_pat, cu) else "NG", f"FD存在 file={fname} cobol={cob_file}")
        if lrecl > 0:
            add("OK" if re.search(r"\bRECORD\s+CONTAINS\s+" + str(lrecl) + r"\s+CHARACTERS\b", cu) else "NG", f"FD LRECL一致 file={fname} lrecl={lrecl}")
        for f in info.get("fields", []):
            raw_name = norm(f.get("field"))
            cob_name = safe_data_name(raw_name)
            if raw_name:
                exists = re.search(r"\b" + re.escape(raw_name) + r"\b", cu) or re.search(r"\b" + re.escape(cob_name.upper()) + r"\b", cu)
                add("OK" if exists else "NG", f"RecordMap項目保持 file={fname} field={raw_name}")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def validate_redefines_occurs(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.24: REDEFINES/OCCURSの静的検証。"""
    lines: List[str] = ["REDEFINES/OCCURS静的検証 V27.24"]
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    cu = (cobol or "").upper()
    add("OK" if not re.search(r"\bREDEFINES\s+([A-Z0-9_-]+).*\bPIC\b.*\bOCCURS\b", cu) else "NG", "REDEFINES行に不自然なOCCURS混在なし")
    add("OK" if not re.search(r"\b(001|005|010|015|020)\s+[A-Z0-9_-]+", cu) else "NG", "3桁レベル番号なし")
    for fname, info in sorted((pre.record_map or {}).items()):
        for f in info.get("fields", []):
            occ = int(f.get("occurs") or 1)
            if occ > 1:
                name = norm(f.get("field"))
                add("OK" if re.search(r"\b" + re.escape(name) + r"\b.*\bOCCURS\s+" + str(occ) + r"\b", cu, re.S) else "NG", f"OCCURS保持 field={name} occurs={occ}")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def validate_open_close(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.25: OPEN/CLOSE構文の静的検証。orphan clauseも検出する。"""
    lines: List[str] = ["OPEN/CLOSE静的検証 V27.25"]
    ok = ng = 0
    direction = _recordmap_file_direction_map(pre)
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    in_proc = False
    orphan_found = False
    for no, line in enumerate(nl(cobol).splitlines(), 1):
        t = line.strip().rstrip(".")
        if re.search(r"\bPROCEDURE\s+DIVISION\b", line, re.I):
            in_proc = True
        if re.match(r"^\s*END\s+PROGRAM\b", line, re.I):
            in_proc = False
        if in_proc and re.match(r"^(INPUT|OUTPUT|I-O|EXTEND)\s+\S+", t, re.I):
            orphan_found = True
            add("NG", f"OPEN orphan clause検出 line={no} text={t}")
        m = re.match(r"OPEN\s+(INPUT|OUTPUT)\s+(.+)$", t, re.I)
        if m:
            mode = m.group(1).upper()
            files = [x for x in re.split(r"\s+", m.group(2).replace(",", " ").strip()) if x]
            bad = [f for f in files if direction.get(norm(f), mode) != mode]
            add("OK" if not bad else "NG", f"OPEN {mode} 方向一致 files={' '.join(files)}" + (f" bad={' '.join(bad)}" if bad else ""))
    if not orphan_found:
        add("OK", "OPEN orphan clauseなし")
    add("OK" if not re.search(r"\bEND-WRITE\b|\bEND\s+WRITE\b", cobol or "", re.I) else "NG", "END-WRITEなし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def static_fd_validation_report(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.24: FD/REDEFINES/OCCURS/OPEN-CLOSEの統合検証。"""
    fd_ok, fd_rep = validate_recordmap_fd(cobol, pre)
    ro_ok, ro_rep = validate_redefines_occurs(cobol, pre)
    oc_ok, oc_rep = validate_open_close(cobol, pre)
    gd_ok, gd_rep = validate_group_definition_complete_v2744(cobol, pre)
    sym_ok, sym_rep = validate_cobol_symbol_collisions(cobol)
    red_ok, red_rep = validate_redefines_overwrite_pollution_v2751(cobol)
    para_ok, para_rep = validate_unique_paragraph_names_v2751(cobol)
    col_ok, col_rep = validate_ibm72_source_lines_v2750(cobol)
    ok = fd_ok and ro_ok and oc_ok and gd_ok and sym_ok and red_ok and para_ok and col_ok
    return ok, fd_rep + "\n" + ro_rep + "\n" + oc_rep + "\n" + gd_rep + "\n" + sym_rep + "\n" + red_rep + "\n" + para_rep + "\n" + col_rep

def validate_ibm_fixed_format(fixed: str) -> Tuple[bool, str]:
    """ADDONLY V27.31: IBM固定形式出力を80桁物理行として検証する。

    - 1-72桁: コード領域。
    - 73-80桁: 空白または8桁シーケンス番号。
    - CBL行は1行目のコンパイラ指示として許容する。
    """
    lines: List[str] = ["IBM固定形式検証 V27.45"]
    fixed = cleanup_compare_escapes_preserve_physical_lines(fixed)
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK":
            ok += 1
        else:
            ng += 1
        lines.append(f"[{stat}] {msg}")

    for no, line in enumerate(nl(fixed).splitlines(), 1):
        if not line:
            continue
        if "\t" in line:
            add("NG", f"{no}行目: TAB文字混入")
            continue
        if len(line) != 80:
            add("NG", f"{no}行目: 80桁ではありません len={len(line)}")
            continue
        code = line[:72]
        seq = line[72:80]
        if not (seq.strip() == "" or re.fullmatch(r"\d{8}", seq)):
            add("NG", f"{no}行目: 73-80桁が空白または8桁数字ではありません value={seq!r}")
            continue
        if no == 1 and code.startswith("CBL "):
            add("OK", f"{no}行目: CBLコンパイラ指示行OK seq={seq}")
            continue
        if code.strip() and not code.startswith("      "):
            add("NG", f"{no}行目: 1-6列目マージン不正")
            continue
        if len(code) >= 7 and code[6] not in {" ", "*", "-", "/"}:
            add("NG", f"{no}行目: 7列目標識不正 value={code[6]!r}")
            continue
        if len(code) >= 11 and code[6] == "-":
            a_area = code[7:11]
            if a_area != "    ":
                add("NG", f"{no}行目: 継続行8-11列目が完全空白ではありません value={a_area!r}")
                continue
            if len(code) >= 12 and code[11] not in {"'", '"'}:
                add("NG", f"{no}行目: 継続行12列目が引用符ではありません value={code[11]!r}")
                continue
        add("OK", f"{no}行目: 固定形式OK len=80 seq={seq}")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def to_ibm_fixed_format_checked(cobol: str) -> Tuple[str, bool, str]:
    """ADDONLY V27.25: IBM固定形式へ変換し、検証レポートも返す。"""
    fixed = to_ibm_fixed_format(cobol)
    ok, rep = validate_ibm_fixed_format(fixed)
    if ok:
        return fixed, ok, rep
    # 念のため再整形。タブ除去と80桁物理行へ補正。
    fixed2 = "\n".join(_ibm_fixed_physical_line(line.replace("\t", "    ")[:72], i + 1) for i, line in enumerate(nl(fixed).splitlines()) if line.strip()) + "\n"
    ok2, rep2 = validate_ibm_fixed_format(fixed2)
    return fixed2, ok2, rep + "\n--- retry ---\n" + rep2
def sync_end(cobol: str, pid: str) -> str:
    s = clean_cobol(cobol)
    p = safe_pid(pid)
    if not re.search(r"\bIDENTIFICATION\s+DIVISION\s*\.", s, re.I):
        s = "IDENTIFICATION DIVISION.\nPROGRAM-ID. " + p + ".\n" + s
    if re.search(r"\bPROGRAM-ID\s*\.\s*[A-Z0-9_-]+\s*\.", s, re.I):
        s = re.sub(r"\bPROGRAM-ID\s*\.\s*[A-Z0-9_-]+\s*\.", f"PROGRAM-ID. {p}.", s, flags=re.I)
    else:
        s = re.sub(r"IDENTIFICATION\s+DIVISION\s*\.", f"IDENTIFICATION DIVISION.\nPROGRAM-ID. {p}.", s, flags=re.I)
    if re.search(r"\bEND\s+PROGRAM\s+[A-Z0-9_-]+\s*\.", s, re.I):
        s = re.sub(r"\bEND\s+PROGRAM\s+[A-Z0-9_-]+\s*\.", f"END PROGRAM {p}.", s, flags=re.I)
    else:
        s = s.rstrip() + f"\nEND PROGRAM {p}.\n"
    return static_cobol_cleanup(s)

def _pic_digits(pic: str) -> int:
    s = (pic or "").upper().replace(" ", "").replace("S", "").replace("V", "")
    total = 0
    i = 0
    while i < len(s):
        if s[i] in "X9A":
            if i + 1 < len(s) and s[i + 1] == "(":
                k = s.find(")", i + 2)
                if k > i and s[i + 2:k].isdigit():
                    total += int(s[i + 2:k]); i = k + 1; continue
            total += 1
        i += 1
    return total

def _pic_storage_len(pic_clause: str) -> int:
    u = (pic_clause or "").upper()
    m = re.search(r"PIC\s+([^.]*)", u)
    body = m.group(1) if m else u
    digits = _pic_digits(body)
    if "COMP-3" in u or "PACKED" in u:
        return (digits + 2) // 2 if digits > 0 else 0
    if "COMP" in u or "BINARY" in u:
        if digits <= 0: return 0
        if digits <= 4: return 2
        if digits <= 9: return 4
        return 8
    return digits

def _infer_scale(raw: str) -> int:
    toks = tokenize(raw or "")
    for i, t in enumerate(toks):
        if norm(t) == "P" and i + 1 < len(toks) and toks[i + 1].isdigit():
            return int(toks[i + 1])
    return 0

def _packed_pic_for(length: int, raw: str) -> str:
    scale = _infer_scale(raw)
    total = max(1, 2 * length - 1)
    int_digits = max(1, total - scale)
    return f"PIC S9({int_digits})V9({scale}) COMP-3" if scale > 0 else f"PIC S9({total}) COMP-3"

def enforce_packed_pic(cobol: str, pre: PreCheckResult) -> str:
    repl: Dict[str, str] = {}
    for _, info in sorted((pre.record_map or {}).items()):
        for f in info.get("fields", []):
            if norm(f.get("type")) == "P" and int(f.get("length") or 0) > 0:
                repl[norm(f.get("field"))] = _packed_pic_for(int(f.get("length") or 0), f.get("raw", ""))
    lines: List[str] = []
    for line in nl(cobol).splitlines():
        m = re.match(r"(\s*(?:0?5|10|15|20|25|30|35|40|45|49|77)\s+)([A-Z0-9_-]+)(.*?PIC\s+)([^.]*)(\.)\s*$", line, re.I)
        if m and norm(m.group(2)) in repl and re.search(r"COMP-3|PACKED", line, re.I):
            lines.append(f"{m.group(1)}{m.group(2)} {repl[norm(m.group(2))]}.")
        else:
            lines.append(line)
    return "\n".join(lines).rstrip() + "\n"

def repair_condition_name_set_literals(cobol: str) -> str:
    return re.sub(r"\bSET\s+([A-Z0-9_-]+)\s+TO\s+['\"][^'\"]*['\"]", r"SET \1 TO TRUE", cobol, flags=re.I)

def repair_reserved_word_data_definitions(cobol: str) -> str:
    lines: List[str] = []
    for line in nl(cobol).splitlines():
        m = re.match(r"\s*(?:0?1|0?5|10|15|20|25|30|35|40|45|49|66|77)\s+([A-Z0-9_-]+)\b", line, re.I)
        if m and norm(m.group(1)) in RESERVED:
            continue
        lines.append(line)
    return "\n".join(lines).rstrip() + "\n"



def repair_display_console_and_special_names(cobol: str) -> str:
    """ADDONLY V27.26: GnuCOBOLで invalid mnemonic identifier になりやすい DISPLAY CONSOLE を除去する。

    補正内容:
    - DISPLAY CONSOLE 'xxx'. -> DISPLAY 'xxx'.
    - SPECIAL-NAMES. / CONSOLE IS SYSOUT. のみで構成されるブロックを削除する。
    - 業務ロジック、CALL、READ/WRITE、MOVE等には触らない。
    """
    lines = nl(cobol).splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        t = line.strip()
        if re.match(r"^SPECIAL-NAMES\s*\.\s*$", t, re.I):
            # SPECIAL-NAMES配下が CONSOLE IS SYSOUT のみならブロックごと削除。
            j = i + 1
            block: List[str] = []
            while j < len(lines):
                nt = lines[j].strip()
                if not nt:
                    block.append(lines[j]); j += 1; continue
                if re.match(r"^(INPUT-OUTPUT|FILE-CONTROL|DATA|PROCEDURE|ENVIRONMENT|CONFIGURATION)\s+(SECTION|DIVISION)\b", nt, re.I):
                    break
                if re.match(r"^[A-Z0-9_-]+\s+SECTION\s*\.\s*$", nt, re.I):
                    break
                block.append(lines[j]); j += 1
            meaningful = [b.strip() for b in block if b.strip()]
            if meaningful and all(re.match(r"^CONSOLE\s+IS\s+SYSOUT\s*\.\s*$", b, re.I) for b in meaningful):
                i = j
                continue
            if not meaningful:
                i = j
                continue
        # DISPLAY CONSOLE -> DISPLAY
        line = re.sub(r"^(\s*)DISPLAY\s+CONSOLE\s+", r"\1DISPLAY ", line, flags=re.I)
        out.append(line)
        i += 1
    return "\n".join(out).rstrip() + "\n"

def enforce_full_area_field_names_from_recordmap(cobol: str, pre: PreCheckResult) -> str:
    """ADDONLY V27.26: RecordMap上の全体エリア名(O1AREA等)をCOBOL DATA DIVISIONへ保持する。

    RecordMapに start=1 / length=LRECL の全体エリア項目があり、COBOL側で名前が消えている場合、
    FDの01レコード直後へ 01 <AREA> REDEFINES <FILE>-RECORD PIC X(LRECL). を追加する。
    コンパイル成功のための最小補正であり、業務ロジックは変更しない。
    """
    text = nl(cobol)
    cu = text.upper()
    additions: Dict[str, List[Tuple[str, int]]] = {}
    for fname, info in sorted((pre.record_map or {}).items()):
        lrecl = int(info.get("lrecl") or 0)
        if lrecl <= 0:
            continue
        for f in info.get("fields", []):
            try:
                st = int(str(f.get("start_pos") or "0") or "0")
            except Exception:
                st = 0
            length = int(f.get("length") or 0)
            name = norm(f.get("field"))
            if st == 1 and length == lrecl and name and name not in {norm(fname), norm(fname)+"-RECORD"}:
                safe_name = safe_data_name(name)
                if not re.search(r"\b" + re.escape(name) + r"\b", cu) and not re.search(r"\b" + re.escape(safe_name.upper()) + r"\b", cu):
                    additions.setdefault(norm(fname), []).append((safe_name, lrecl))
    if not additions:
        return cobol
    lines = text.splitlines()
    out: List[str] = []
    current_fd = ""
    inserted_for: set = set()
    for line in lines:
        out.append(line)
        mfd = re.match(r"^\s*FD\s+([A-Z0-9_-]+)\b", line, re.I)
        if mfd:
            current_fd = norm(mfd.group(1))
            continue
        if current_fd and current_fd in additions and current_fd not in inserted_for:
            # 01 <file>-record PIC X(n). の直後へ追加する。
            m01 = re.match(r"^(\s*)01\s+([A-Z0-9_-]+)\s+PIC\s+X\s*\(\s*(\d+)\s*\)\s*\.\s*$", line, re.I)
            if m01:
                rec_name = m01.group(2)
                for area_name, lrecl in additions[current_fd]:
                    out.append(f"01 {area_name} REDEFINES {rec_name} PIC X({lrecl}).")
                inserted_for.add(current_fd)
                current_fd = ""
    return "\n".join(out).rstrip() + "\n"


def repair_redefines_same_level(cobol: str) -> str:
    """ADDONLY V27.28: REDEFINES項目のレベル番号を対象項目と同一化する。

    例:
        01 LM.
            05 WKYYYY PIC X(4).
            05 FILLER PIC X(1).
            05 WKMM   PIC 9(2).
        01 WYYYY REDEFINES WKYYYY PIC 9(4).

    修正後:
        01 LM.
            05 WKYYYY PIC X(4).
            05 WYYYY REDEFINES WKYYYY PIC 9(4).
            05 FILLER PIC X(1).
            05 WKMM   PIC 9(2).

    方針:
    - 業務ロジックは触らない。
    - DATA DIVISION内の単一行データ定義だけを対象にする。
    - 対象項目が既出で、REDEFINES項目のレベルが異なる場合だけ補正する。
    - 可能な場合はREDEFINES対象の直後へ移動する。
    """
    lines = nl(cobol).splitlines()
    data_defs: Dict[str, Tuple[int, str, str]] = {}
    data_line = re.compile(r"^(\s*)(0?[1-9]|[1-4][0-9]|66|77|88)\s+([A-Z0-9_-]+)\b(.*)$", re.I)
    # まず対象候補を全行から抽出する。
    for i, line in enumerate(lines):
        m = data_line.match(line)
        if not m:
            continue
        level = m.group(2).zfill(2) if len(m.group(2)) == 1 else m.group(2)
        name = norm(m.group(3))
        if name and name not in data_defs:
            data_defs[name] = (i, level, m.group(1))

    insertions: Dict[int, List[str]] = {}
    skip_indexes: set = set()
    for i, line in enumerate(lines):
        m = data_line.match(line)
        if not m:
            continue
        rest = m.group(4) or ""
        rm = re.search(r"\bREDEFINES\s+([A-Z0-9_-]+)\b", rest, re.I)
        if not rm:
            continue
        current_level = m.group(2).zfill(2) if len(m.group(2)) == 1 else m.group(2)
        name = m.group(3)
        target = norm(rm.group(1))
        if target not in data_defs:
            continue
        target_idx, target_level, target_indent = data_defs[target]
        if current_level == target_level:
            continue
        # 対象と同じレベル・同じインデントへ補正する。
        fixed = f"{target_indent}{target_level} {name}{rest}".rstrip()
        if not fixed.rstrip().endswith('.') and line.strip().endswith('.'):
            fixed += '.'
        # 対象が前方にある場合だけ対象直後へ移動。後方の場合はその場で補正する。
        if target_idx < i:
            insertions.setdefault(target_idx, []).append(fixed)
            skip_indexes.add(i)
        else:
            lines[i] = fixed

    if not insertions and not skip_indexes:
        return cobol
    out: List[str] = []
    for i, line in enumerate(lines):
        if i in skip_indexes:
            continue
        out.append(line)
        if i in insertions:
            out.extend(insertions[i])
    return "\n".join(out).rstrip() + "\n"


def repair_select_assign_ddname(cobol: str) -> str:
    """ADDONLY V27.31: IBM Enterprise COBOL/JCL DD名連携向けにSELECT ASSIGN句を8桁DDNAMEへ正規化する。

    - JCL DDNAMEは最大8文字として扱う。
    - ASSIGN TO 'IN1.dat' / "INPUTFILE01" / INPUTFILE01 は、SELECT名由来の safe_ddname へ寄せる。
    - COBOLのSELECT名そのものは維持し、ASSIGN TO側だけDDNAME化する。
    """
    out: List[str] = []
    pat_quoted = re.compile(r"^(\s*SELECT\s+([A-Z0-9_-]+)\s+ASSIGN\s+TO\s+)(['\"])(.*?)(['\"])(\s*\.)?\s*$", re.I)
    pat_plain = re.compile(r"^(\s*SELECT\s+([A-Z0-9_-]+)\s+ASSIGN\s+TO\s+)([^.\s]+)(\s*\.)?\s*$", re.I)
    for line in nl(cobol).splitlines():
        raw = line.rstrip()
        m = pat_quoted.match(raw)
        if m:
            dd = safe_ddname(m.group(2))
            out.append(f"{m.group(1)}{dd}.")
            continue
        m = pat_plain.match(raw)
        if m:
            dd = safe_ddname(m.group(2))
            out.append(f"{m.group(1)}{dd}.")
            continue
        out.append(raw)
    return "\n".join(out).rstrip() + "\n"

def repair_group_initialize_for_comp3(cobol: str) -> str:
    """ADDONLY V27.29: COMP-3を含む集団項目へのMOVE SPACESをINITIALIZEへ補正する。

    MOVE SPACES TO <group> が、配下またはREDEFINES関連にCOMP-3を含む集団項目を対象にする場合、
    IBM Enterprise COBOL環境で数値項目の不当データを誘発し得るため INITIALIZE <group> へ寄せる。
    """
    lines = nl(cobol).splitlines()
    data_line = re.compile(r"^(\s*)(0?[1-9]|[1-4][0-9]|66|77|88)\s+([A-Z0-9_-]+)\b(.*)$", re.I)
    stack: List[Tuple[int, str]] = []
    comp3_groups: set = set()
    redefine_to: Dict[str, str] = {}

    for line in lines:
        m = data_line.match(line)
        if not m:
            continue
        level = int(m.group(2))
        name = norm(m.group(3))
        rest = m.group(4) or ""
        while stack and stack[-1][0] >= level:
            stack.pop()
        rm = re.search(r"\bREDEFINES\s+([A-Z0-9_-]+)\b", rest, re.I)
        if rm:
            redefine_to[name] = norm(rm.group(1))
        is_group = " PIC " not in (" " + rest.upper() + " ")
        if is_group and name:
            stack.append((level, name))
        if "COMP-3" in rest.upper() or "PACKED-DECIMAL" in rest.upper():
            for _, g in stack:
                comp3_groups.add(g)
            if name:
                comp3_groups.add(name)
    # REDEFINES元/先のどちらかがCOMP-3含有なら双方を危険領域扱いする。
    changed = True
    while changed:
        changed = False
        for child, parent in list(redefine_to.items()):
            if child in comp3_groups and parent not in comp3_groups:
                comp3_groups.add(parent); changed = True
            if parent in comp3_groups and child not in comp3_groups:
                comp3_groups.add(child); changed = True

    out: List[str] = []
    for line in lines:
        def repl(m: re.Match) -> str:
            indent, target, dot = m.group(1), m.group(2), m.group(3) or ""
            if norm(target) in comp3_groups:
                return f"{indent}INITIALIZE {target}{dot}"
            return m.group(0)
        # ADDONLY V27.42: MOVE SPACE / MOVE SPACES / MOVE ALL SPACES と空白揺れを許容する。
        line2 = re.sub(r"^(\s*)MOVE\s+(?:ALL\s+)?SPACES?\s+TO\s+([A-Z0-9_-]+)(\.)?\s*$", repl, line, flags=re.I)
        out.append(line2.rstrip())
    return "\n".join(out).rstrip() + "\n"

def repair_initialize_redefines_area_to_move_spaces(cobol: str) -> str:
    """ADDONLY V27.42: REDEFINESされた全体エリアへのINITIALIZEを元レコードへのMOVE SPACESへ戻す。

    個別名ではなく、DATA DIVISION上のREDEFINES関係だけを根拠にする汎用補正。
    O1AREA等の全体ビューを初期化するより、元レコード名へMOVE SPACESする方を優先する。
    """
    text = nl(cobol)
    data_line = re.compile(r"^\s*(0?1|0?5|10|15|20|25|30|35|40|45|49|66|77)\s+([A-Z0-9_-]+)\b(.*)$", re.I)
    redefine_to: Dict[str, str] = {}
    for line in text.splitlines():
        m = data_line.match(line)
        if not m:
            continue
        name = norm(m.group(2))
        rest = m.group(3) or ""
        rm = re.search(r"\bREDEFINES\s+([A-Z0-9_-]+)\b", rest, re.I)
        if rm and name:
            redefine_to[name] = norm(rm.group(1))
    if not redefine_to:
        return cobol
    out: List[str] = []
    init_pat = re.compile(r"^(\s*)INITIALIZE\s+([A-Z0-9_-]+)(\.)?\s*$", re.I)
    for line in text.splitlines():
        m = init_pat.match(line)
        if m:
            indent, target, dot = m.group(1), norm(m.group(2)), m.group(3) or ""
            base = redefine_to.get(target)
            if base:
                out.append(f"{indent}MOVE SPACES TO {base}{dot}")
                continue
        out.append(line.rstrip())
    return "\n".join(out).rstrip() + "\n"

def validate_ibm_fixed_from_free(cobol: str) -> Tuple[bool, str]:
    """ADDONLY V27.29: Free Formatソースを固定形式へ仮変換して事前検証する。"""
    fixed, ok, report = to_ibm_fixed_format_checked(cobol)
    return ok, report

def _recordmap_child_specs_by_parent(pre: PreCheckResult) -> Dict[str, List[Dict[str, Any]]]:
    """ADDONLY V27.38: RecordMapから親GROUPごとの子項目定義を順序付きで返す。"""
    mp: Dict[str, List[Dict[str, Any]]] = {}
    for _, info in sorted((pre.record_map or {}).items()):
        for f in info.get("fields", []):
            parent = norm(f.get("parent"))
            field = norm(f.get("field"))
            if parent and field:
                mp.setdefault(parent, []).append(f)
    def sort_key(f: Dict[str, Any]) -> Tuple[int, int, str]:
        off = str(f.get("offset") or "").replace("+", "").strip()
        try:
            off_i = int(off) if off else 0
        except Exception:
            off_i = 0
        try:
            line_i = int(f.get("line_no") or 0)
        except Exception:
            line_i = 0
        return (off_i, line_i, norm(f.get("field")))
    for k in list(mp.keys()):
        mp[k] = sorted(mp[k], key=sort_key)
    return mp

def _pic_clause_from_recordmap_field(f: Dict[str, Any]) -> str:
    """ADDONLY V27.38: RecordMap項目からCOBOL PIC句を生成する。"""
    typ = norm(f.get("type"))
    length = int(f.get("length") or 1)
    raw = str(f.get("raw") or "")
    if typ == "P":
        return _packed_pic_for(length, raw)
    if typ == "N":
        scale = _infer_scale(raw)
        if scale > 0:
            digits = max(1, length)
            int_digits = max(1, digits - scale)
            return f"PIC 9({int_digits})V9({scale})"
        return f"PIC 9({max(1, length)})"
    return f"PIC X({max(1, length)})"

def _level_int_from_line(line: str) -> Optional[int]:
    m = re.match(r"^\s*(\d{2})\s+[A-Z0-9_-]+\b", line, re.I)
    return int(m.group(1)) if m else None

def _child_level_for_group(level: int) -> int:
    # ADDONLY V27.38: COBOL標準レベルに丸める。01の子は05、05の子は10。
    if level <= 1:
        return 5
    if level < 49:
        return min(49, level + 5)
    return 49

def repair_group_definition_complete_from_recordmap(cobol: str, pre: PreCheckResult) -> str:
    """ADDONLY V27.38: GROUP MOVE先/既存GROUP定義の子項目不足をRecordMapから補完する。

    個別名補正ではなく、RecordMapの親子関係を使う汎用補正。
    GROUP MOVEを保持する場合、受信先GROUPに子項目が一部しかないとMOVE意味が崩れるため、
    親GROUP定義配下の全子項目を補完する。
    """
    children = _recordmap_child_specs_by_parent(pre)
    if not children:
        return cobol
    text = nl(cobol)
    lines = text.splitlines()
    out = list(lines)
    # COBOL上に定義されている親GROUPだけを補完対象にする。
    i = 0
    while i < len(out):
        line = out[i]
        m = re.match(r"^(\s*)(\d{2})\s+([A-Z0-9_-]+)\b(.*)$", line, re.I)
        if not m:
            i += 1
            continue
        indent, level_s, name, rest = m.group(1), m.group(2), norm(m.group(3)), m.group(4)
        level = int(level_s)
        # PIC句を持つ基本項目はGROUPではないため対象外。
        if name not in children or re.search(r"\bPIC\b|\bPICTURE\b", rest, re.I):
            i += 1
            continue
        # 既存GROUPブロック範囲を取得。
        j = i + 1
        existing = set()
        while j < len(out):
            # DATA DIVISION外へ出たらGROUPブロック終了。PROCEDURE配下へ子項目を挿入しない。
            if re.search(r"\b(PROCEDURE|ENVIRONMENT|IDENTIFICATION)\s+DIVISION\b", out[j], re.I):
                break
            if re.match(r"^\s*[A-Z0-9_-]+\s+SECTION\s*\.", out[j], re.I):
                break
            lv = _level_int_from_line(out[j])
            if lv is not None and lv <= level:
                break
            mm = re.match(r"^\s*\d{2}\s+([A-Z0-9_-]+)\b", out[j], re.I)
            if mm:
                existing.add(norm(mm.group(1)))
            j += 1
        missing_lines: List[str] = []
        child_level = _child_level_for_group(level)
        child_indent = indent + "    "
        for f in children.get(name, []):
            child = norm(f.get("field"))
            if not child or child in existing:
                continue
            safe_child = safe_data_name(child)
            if norm(safe_child) in existing:
                continue
            pic = _pic_clause_from_recordmap_field(f)
            missing_lines.append(f"{child_indent}{child_level:02d} {safe_child} {pic}.")
            existing.add(norm(safe_child))
        if missing_lines:
            out[j:j] = missing_lines
            i = j + len(missing_lines)
        else:
            i += 1
    return "\n".join(out).rstrip() + "\n"

def validate_group_definition_complete(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """ADDONLY V27.38: GROUP定義の全子項目再現を検証する。"""
    lines = ["GROUP定義完全性検証 V27.38"]
    ok = ng = 0
    children = _recordmap_child_specs_by_parent(pre)
    cu = nl(cobol or "").upper()
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    for parent, specs in sorted(children.items()):
        # COBOLに親GROUP自体がない場合はここでは不問。他検証で拾う。
        pm = re.search(r"^\s*(\d{2})\s+" + re.escape(parent) + r"\b(?!.*\bPIC\b).*?$", cu, re.I | re.M)
        if not pm:
            continue
        start = pm.end()
        parent_level = int(pm.group(1))
        tail = cu[start:]
        stop = re.search(r"^\s*(\d{2})\s+[A-Z0-9_-]+\b", tail, re.I | re.M)
        block = tail[:stop.start()] if stop and int(stop.group(1)) <= parent_level else tail
        for f in specs:
            child = norm(f.get("field"))
            if child:
                add("OK" if re.search(r"\b" + re.escape(child) + r"\b", block) else "NG", f"GROUP子項目定義保持 parent={parent} child={child}")
    if ok + ng == 0:
        add("OK", "対象GROUPなし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def orphan_file_names_from_easy(easy: str) -> Dict[str, str]:
    """ADDONLY V27.39: FILE宣言が無いがREAD/PUT/OPEN/CLOSEに出るORPHAN FILEを抽出する。"""
    out: Dict[str, str] = {}
    for line in nl(easy).splitlines():
        for fname, d in detect_files(line):
            if fname and fname not in RESERVED:
                prev = out.get(fname, "UNKNOWN")
                out[fname] = d if prev == "UNKNOWN" and d != "UNKNOWN" else prev
    return out

def _insert_before_section(text: str, section_regex: str, insert_lines: List[str]) -> str:
    """ADDONLY V27.39: 指定SECTION直前へ行を挿入する小ヘルパ。"""
    lines = nl(text).splitlines()
    pos = None
    for i, line in enumerate(lines):
        if re.search(section_regex, line, re.I):
            pos = i
            break
    if pos is None:
        lines.extend(insert_lines)
    else:
        lines[pos:pos] = insert_lines
    return "\n".join(lines).rstrip() + "\n"

def repair_orphan_file_definitions_from_recordmap(cobol: str, pre: PreCheckResult) -> str:
    """ADDONLY V27.39: RecordMapにあるがCOBOL上SELECT/FDが無いファイル定義を安全に補完する。

    - OPEN/READ/PUTだけでFILE宣言が無いEASYでも、run_precheckのRecordMapへファイルが入る。
    - Gemini出力がFD/SELECTを落とした場合だけ、最小限のSELECT/FD/01レコードを補完する。
    - 項目情報が無いORPHAN FILEはLRECL分のFILLERだけを作る。
    """
    s = nl(cobol)
    if not pre or not pre.record_map:
        return s
    upper = s.upper()
    select_add: List[str] = []
    fd_add: List[str] = []
    for fname, info in sorted((pre.record_map or {}).items()):
        cob_file = _recordmap_file_cobol_name(fname)
        candidates = {norm(fname), norm(cob_file)}
        has_select = any(re.search(r"\bSELECT\s+" + re.escape(x) + r"\b", upper) for x in candidates if x)
        has_fd = any(re.search(r"\bFD\s+" + re.escape(x) + r"\b", upper) for x in candidates if x)
        direction = str(info.get("direction") or "UNKNOWN").upper()
        lrecl = int(info.get("lrecl") or 0)
        rec_name = safe_data_name(cob_file + "-RECORD")
        if not has_select:
            select_add.append(f"    SELECT {cob_file} ASSIGN TO {cob_file}")
            select_add.append("        ORGANIZATION IS LINE SEQUENTIAL.")
        if not has_fd:
            fd_add.append(f"FD {cob_file}")
            if lrecl > 0:
                fd_add.append(f"    RECORD CONTAINS {lrecl} CHARACTERS")
            fd_add.append(f"    DATA RECORD IS {rec_name}.")
            fd_add.append(f"01 {rec_name}.")
            physical = [x for x in info.get("fields", []) if str(x.get("start_pos") or "").strip()]
            if physical:
                for f in physical:
                    child = safe_data_name(norm(f.get("field")))
                    pic = _pic_clause_from_recordmap_field(f)
                    occ = int(f.get("occurs") or 1)
                    if occ > 1:
                        fd_add.append(f"    05 {child} OCCURS {occ} TIMES.")
                        fd_add.append(f"       10 {child}-ITEM {pic}.")
                    else:
                        fd_add.append(f"    05 {child} {pic}.")
            elif lrecl > 0:
                fd_add.append(f"    05 FILLER PIC X({lrecl}).")
            fd_add.append("")
    if select_add:
        if not re.search(r"\bFILE-CONTROL\s*\.", s, re.I):
            s = re.sub(r"\bINPUT-OUTPUT\s+SECTION\s*\.", "INPUT-OUTPUT SECTION.\nFILE-CONTROL.", s, flags=re.I)
        s = _insert_before_section(s, r"\bDATA\s+DIVISION\b", select_add + [""])
    if fd_add:
        if not re.search(r"\bFILE\s+SECTION\s*\.", s, re.I):
            s = re.sub(r"\bDATA\s+DIVISION\s*\.", "DATA DIVISION.\nFILE SECTION.", s, flags=re.I)
        s = _insert_before_section(s, r"\bWORKING-STORAGE\s+SECTION\b|\bPROCEDURE\s+DIVISION\b", fd_add)
    return s.rstrip() + "\n"

def _recordmap_group_length_map(pre: PreCheckResult) -> Dict[str, int]:
    """ADDONLY V27.39: RecordMap親GROUPごとのバイト長を算出する。"""
    out: Dict[str, int] = {}
    # 親そのものの長さが定義されていれば最優先。
    for _, info in sorted((pre.record_map or {}).items()):
        for f in info.get("fields", []):
            name = norm(f.get("field"))
            length = int(f.get("length") or 0)
            occurs = int(f.get("occurs") or 1)
            if name and length > 0:
                out[name] = max(out.get(name, 0), length * max(1, occurs))
    # 子項目のoffset/lengthから親長を補強。
    for parent, specs in _recordmap_child_specs_by_parent(pre).items():
        max_end = 0
        for f in specs:
            off_s = str(f.get("offset") or "").replace("+", "").strip()
            try:
                off = int(off_s) if off_s else 0
            except Exception:
                off = 0
            length = int(f.get("length") or 0) * max(1, int(f.get("occurs") or 1))
            max_end = max(max_end, off + length)
        if max_end > 0:
            out[parent] = max(out.get(parent, 0), max_end)
    return out

def _pair_group_children(src: str, dst: str, pre: PreCheckResult) -> List[Tuple[str, str]]:
    """ADDONLY V27.39: 親GROUP長不一致時の展開用に子項目を汎用ペアリングする。"""
    specs = _recordmap_child_specs_by_parent(pre)
    src_specs = specs.get(norm(src), [])
    dst_specs = specs.get(norm(dst), [])
    if not src_specs or not dst_specs:
        return []
    dst_by_suffix: Dict[str, str] = {}
    for d in dst_specs:
        dn = norm(d.get("field"))
        suffix = re.sub(r"^[A-Z]+[0-9]*", "", dn)
        dst_by_suffix[suffix or dn] = dn
    pairs: List[Tuple[str, str]] = []
    used = set()
    for i, sf in enumerate(src_specs):
        sn = norm(sf.get("field"))
        suffix = re.sub(r"^[A-Z]+[0-9]*", "", sn)
        dn = dst_by_suffix.get(suffix or sn)
        if not dn and i < len(dst_specs):
            dn = norm(dst_specs[i].get("field"))
        if sn and dn and dn not in used:
            pairs.append((sn, dn)); used.add(dn)
    return pairs

def repair_group_move_length_mismatch_auto_expand(cobol: str, pre: PreCheckResult) -> str:
    """ADDONLY V27.39: GROUP MOVE長不一致時だけ、RecordMap子項目MOVEへ自動展開する。"""
    lengths = _recordmap_group_length_map(pre)
    if not lengths:
        return cobol
    out: List[str] = []
    changed = False
    pat = re.compile(r"^(\s*)MOVE\s+([A-Z0-9_-]+)\s*\(\s*([A-Z0-9_-]+)\s*\)\s+TO\s+([A-Z0-9_-]+)\s*\.\s*$", re.I)
    for line in nl(cobol).splitlines():
        m = pat.match(line)
        if not m:
            out.append(line); continue
        indent, src, idx, dst = m.group(1), norm(m.group(2)), norm(m.group(3)), norm(m.group(4))
        slen, dlen = lengths.get(src, 0), lengths.get(dst, 0)
        if slen > 0 and dlen > 0 and slen != dlen:
            pairs = _pair_group_children(src, dst, pre)
            if pairs:
                out.append(f"{indent}*> V27.39 GROUP MOVE LENGTH MISMATCH AUTO EXPAND SRC={src}({slen}) DST={dst}({dlen})")
                for sc, dc in pairs:
                    out.append(f"{indent}MOVE {sc}({idx}) TO {dc}.")
                changed = True
                continue
        out.append(line)
    return "\n".join(out).rstrip() + "\n" if changed else cobol

def group_move_length_validation(easy: str, cobol: str, pre: PreCheckResult) -> Tuple[bool, str, int, int]:
    """ADDONLY V27.39: Business Diff用のGROUP MOVE長一致検証。"""
    lines = ["GROUP MOVE LENGTH CHECK V27.39"]
    ok = ng = 0
    lengths = _recordmap_group_length_map(pre)
    cu = nl(cobol or "").upper()
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    for dst, src, idx in _extract_easy_assignments(easy):
        if idx and src in lengths and dst in lengths:
            slen, dlen = lengths.get(src, 0), lengths.get(dst, 0)
            group_move_exists = re.search(r"\bMOVE\s+" + re.escape(src) + r"\s*\(\s*" + re.escape(idx) + r"\s*\)\s+TO\s+" + re.escape(dst) + r"\b", cu)
            if slen == dlen:
                add("OK" if group_move_exists else "NG", f"GROUP LEN一致 MOVE保持 src={src} len={slen} dst={dst} len={dlen}")
            else:
                pairs = _pair_group_children(src, dst, pre)
                expanded_ok = bool(pairs) and all(re.search(r"\bMOVE\s+" + re.escape(sc) + r"\s*\(\s*" + re.escape(idx) + r"\s*\)\s+TO\s+" + re.escape(dc) + r"\b", cu) for sc, dc in pairs)
                add("OK" if expanded_ok and not group_move_exists else "NG", f"GROUP LEN不一致時の子項目展開 src={src} len={slen} dst={dst} len={dlen}")
    if ok + ng == 0:
        add("OK", "GROUP MOVE長検証対象なし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n", ok, ng


# ============================================================
# ADDONLY V27.40: COBOL全識別子名前空間衝突検査/補正
# ============================================================

COBOL_PROCEDURE_RESERVED_WORDS = {
    "ACCEPT", "ADD", "CALL", "CANCEL", "CLOSE", "COMPUTE", "CONTINUE", "DELETE",
    "DISPLAY", "DIVIDE", "ELSE", "END", "END-ADD", "END-CALL", "END-COMPUTE",
    "END-DELETE", "END-DIVIDE", "END-EVALUATE", "END-IF", "END-MULTIPLY", "END-PERFORM",
    "END-READ", "END-REWRITE", "END-SEARCH", "END-START", "END-STRING", "END-SUBTRACT",
    "END-UNSTRING", "END-WRITE", "ENTRY", "EVALUATE", "EXIT", "GOBACK", "GO", "IF",
    "INITIALIZE", "INSPECT", "MERGE", "MOVE", "MULTIPLY", "OPEN", "PERFORM", "READ",
    "RELEASE", "RETURN", "REWRITE", "SEARCH", "SET", "SORT", "START", "STOP", "STRING",
    "SUBTRACT", "UNSTRING", "USE", "WRITE", "WHEN"
}

@dataclass
class CobolSymbol:
    name: str
    kind: str
    line_no: int
    raw: str = ""


def _strip_cobol_literal_for_scan(line: str) -> str:
    """文字列リテラル内の識別子を誤検知しないため、引用符内を空白化する。"""
    out = []
    in_s = False
    in_d = False
    for ch in line or "":
        if ch == "'" and not in_d:
            in_s = not in_s
            out.append(" ")
        elif ch == '"' and not in_s:
            in_d = not in_d
            out.append(" ")
        else:
            out.append(" " if (in_s or in_d) else ch)
    return "".join(out)


def _is_probable_paragraph_label_line(line: str) -> Optional[str]:
    """PROCEDURE DIVISION内の段落ラベルだけを抽出する。文は対象外。"""
    t = _strip_cobol_literal_for_scan(line).strip()
    if not t or t.startswith(("*", "*>")):
        return None
    m = re.fullmatch(r"([A-Z0-9][A-Z0-9_-]*)\s*\.", t, re.I)
    if not m:
        return None
    name = norm(m.group(1))
    if not name or name in RESERVED or name in COBOL_PROCEDURE_RESERVED_WORDS:
        return None
    return name


def _is_probable_section_label_line(line: str) -> Optional[str]:
    """PROCEDURE DIVISION内のSECTIONラベルだけを抽出する。"""
    t = _strip_cobol_literal_for_scan(line).strip()
    m = re.fullmatch(r"([A-Z0-9][A-Z0-9_-]*)\s+SECTION\s*\.", t, re.I)
    if not m:
        return None
    name = norm(m.group(1))
    if not name or name in RESERVED or name in COBOL_PROCEDURE_RESERVED_WORDS:
        return None
    return name


def collect_cobol_symbols(cobol: str) -> List[CobolSymbol]:
    """ADDONLY V27.40: COBOL全識別子を名前空間別に収集する。"""
    symbols: List[CobolSymbol] = []
    in_proc = False
    data_level_re = re.compile(r"^\s*(?:0?1|0?5|10|15|20|25|30|35|40|45|49|66|77|88)\s+([A-Z0-9][A-Z0-9_-]*)\b", re.I)
    for no, line in enumerate(nl(cobol).splitlines(), 1):
        scan = _strip_cobol_literal_for_scan(line)
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan, re.I):
            in_proc = True
        if re.match(r"\s*END\s+PROGRAM\b", scan, re.I):
            in_proc = False
        if not in_proc:
            msel = re.match(r"\s*SELECT\s+([A-Z0-9][A-Z0-9_-]*)\b", scan, re.I)
            if msel:
                symbols.append(CobolSymbol(norm(msel.group(1)), "SELECT", no, line.rstrip()))
            mfd = re.match(r"\s*FD\s+([A-Z0-9][A-Z0-9_-]*)\b", scan, re.I)
            if mfd:
                symbols.append(CobolSymbol(norm(mfd.group(1)), "FD", no, line.rstrip()))
            md = data_level_re.match(scan)
            if md:
                nm = norm(md.group(1))
                if nm and nm != "FILLER" and nm not in RESERVED:
                    symbols.append(CobolSymbol(nm, "DATA", no, line.rstrip()))
        else:
            sec = _is_probable_section_label_line(line)
            if sec:
                symbols.append(CobolSymbol(sec, "SECTION", no, line.rstrip()))
                continue
            para = _is_probable_paragraph_label_line(line)
            if para:
                symbols.append(CobolSymbol(para, "PARAGRAPH", no, line.rstrip()))
    return symbols


def _make_unique_procedure_name(old: str, used: set, kind: str) -> str:
    suffix = "-SEC" if kind == "SECTION" else "-PARA"
    base = safe_data_name(old + suffix, "P")
    if len(base) > 30:
        base = base[:30].rstrip("-")
    cand = base
    n = 1
    while cand in used or cand in RESERVED or cand in COBOL_PROCEDURE_RESERVED_WORDS:
        tail = f"-{n}"
        cand = (base[:30-len(tail)].rstrip("-") + tail)[:30]
        n += 1
    used.add(cand)
    return cand


def cobol_symbol_collision_map(cobol: str) -> Dict[str, List[CobolSymbol]]:
    """ADDONLY V27.40: コンパイル阻害になりやすい名前空間衝突だけを返す。

    SELECT名とFD名の同名はCOBOL上の通常構造なので衝突扱いしない。
    DATA名同士も親GROUP配下で同名が許容される処理系/書き方があるため、ここでは過剰検出しない。
    Compile阻害実績のある「PROCEDUREラベル名がFILE/DATA名と衝突するケース」と
    「SECTION/PARAGRAPHラベル同士の同名重複」を対象にする。
    """
    mp: Dict[str, List[CobolSymbol]] = {}
    for sym in collect_cobol_symbols(cobol):
        if not sym.name:
            continue
        mp.setdefault(sym.name, []).append(sym)
    out: Dict[str, List[CobolSymbol]] = {}
    for name, syms in mp.items():
        proc = [x for x in syms if x.kind in {"SECTION", "PARAGRAPH"}]
        non_proc = [x for x in syms if x.kind in {"SELECT", "FD", "DATA"}]
        if proc and non_proc:
            out[name] = syms
        elif len(proc) > 1:
            out[name] = proc
    return out


def validate_cobol_symbol_collisions(cobol: str) -> Tuple[bool, str]:
    """ADDONLY V27.40: SELECT/FD/DATA/SECTION/PARAGRAPHの重複を診断する。"""
    lines = ["COBOL識別子名前空間衝突検証 V27.40"]
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    collisions = cobol_symbol_collision_map(cobol)
    if not collisions:
        add("OK", "SELECT/FD/DATA/SECTION/PARAGRAPH名の重複なし")
    else:
        for name, syms in sorted(collisions.items()):
            detail = ", ".join(f"{x.kind}@{x.line_no}" for x in syms)
            add("NG", f"識別子重複 name={name} locations={detail}")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def repair_cobol_procedure_symbol_collisions(cobol: str) -> str:
    """ADDONLY V27.40: 名前衝突時はPROCEDURE側ラベルのみ汎用的にリネームする。

    DATA/FD/SELECT名は業務データ名であり変更しない。
    SECTION/PARAGRAPH名だけを -SEC / -PARA 付きへ変更し、PERFORM/GO TO/THRU参照も同時に補正する。
    """
    text = nl(cobol)
    symbols = collect_cobol_symbols(text)
    used = {s.name for s in symbols if s.name}
    non_proc_names = {s.name for s in symbols if s.kind in {"SELECT", "FD", "DATA"}}
    by_name: Dict[str, List[CobolSymbol]] = {}
    for sym in symbols:
        by_name.setdefault(sym.name, []).append(sym)
    rename: Dict[str, str] = {}
    for name, syms in sorted(by_name.items()):
        proc_syms = [x for x in syms if x.kind in {"SECTION", "PARAGRAPH"}]
        if not proc_syms:
            continue
        # 非PROCEDURE名と衝突、または同名PROCEDUREラベルが複数ある場合だけPROCEDURE側を改名する。
        if name in non_proc_names or len(proc_syms) > 1:
            kind = "SECTION" if any(x.kind == "SECTION" for x in proc_syms) else "PARAGRAPH"
            rename[name] = _make_unique_procedure_name(name, used, kind)
    if not rename:
        return text
    out: List[str] = []
    in_proc = False
    for line in text.splitlines():
        scan = _strip_cobol_literal_for_scan(line)
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan, re.I):
            in_proc = True
            out.append(line.rstrip())
            continue
        if re.match(r"\s*END\s+PROGRAM\b", scan, re.I):
            in_proc = False
            out.append(line.rstrip())
            continue
        if not in_proc:
            out.append(line.rstrip())
            continue
        sec = _is_probable_section_label_line(line)
        para = _is_probable_paragraph_label_line(line)
        if sec and sec in rename:
            indent = re.match(r"^(\s*)", line).group(1)
            out.append(f"{indent}{rename[sec]} SECTION.")
            continue
        if para and para in rename:
            indent = re.match(r"^(\s*)", line).group(1)
            out.append(f"{indent}{rename[para]}.")
            continue
        new_line = line.rstrip()
        for old, new in rename.items():
            # PROCEDURE参照だけ補正する。OPEN/READ/WRITE/CLOSE等のファイル参照は置換しない。
            new_line = re.sub(r"\b(PERFORM\s+)" + re.escape(old) + r"\b", r"\1" + new, new_line, flags=re.I)
            new_line = re.sub(r"\b(GO\s+TO\s+)" + re.escape(old) + r"\b", r"\1" + new, new_line, flags=re.I)
            new_line = re.sub(r"\b(THRU|THROUGH)\s+" + re.escape(old) + r"\b", lambda m, nn=new: f"{m.group(1)} {nn}", new_line, flags=re.I)
        out.append(new_line)
    return "\n".join(out).rstrip() + "\n"


def final_output_html_escape_cleanup(cobol: str) -> str:
    """V27.44: 最終出力直前のHTML/Markdown比較演算子エスケープ完全除去。"""
    s = normalize_compare_escapes(cobol or "")
    prev = None
    while prev != s:
        prev = s
        s = html.unescape(s)
        s = normalize_compare_escapes(s)
        s = re.sub(r"\\(?=[<>])", "", s)
    return "\n".join(x.rstrip() for x in nl(s).splitlines()).rstrip() + "\n"


def finalize_cobol_v2740(cobol: str) -> str:
    """V27.44: Compile/IBM Fixed/ZIP出力直前に必ず通す最終整形。"""
    s = final_output_html_escape_cleanup(cobol)
    s = repair_cobol_procedure_symbol_collisions(s)
    s = final_output_html_escape_cleanup(s)
    s = format_procedure_if_nesting_v2744(s)
    s = final_output_html_escape_cleanup(s)
    return "\n".join(x.rstrip() for x in nl(s).splitlines()).rstrip() + "\n"


def validate_final_output_gate_v2743(cobol: str) -> Tuple[bool, str]:
    """V27.44: 最終出力直前の汎用ゲート。比較演算子漏れ、識別子衝突、IFネストを再確認する。"""
    lines: List[str] = ["FINAL OUTPUT GATE V27.49"]
    ok = 0
    ng = 0

    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK":
            ok += 1
        else:
            ng += 1
        lines.append(f"[{stat}] {msg}")

    raw = cobol or ""
    normed = final_output_html_escape_cleanup(raw)
    leaks = detect_markdown_escape_leak(raw)
    if has_compare_escape_leak_v2744(raw) or has_compare_escape_leak_v2744(normed):
        leaks.append("比較演算子HTML/Markdownエスケープが残っています")
    add("OK" if not leaks else "NG", "HTML/Markdown比較演算子エスケープなし" + ((" 検出=" + ";".join(sorted(set(leaks)))) if leaks else ""))

    sym_ok, sym_rep = validate_cobol_symbol_collisions(normed)
    add("OK" if sym_ok else "NG", "COBOL識別子名前空間衝突なし" + (" NGあり" if not sym_ok else ""))

    if_ok, if_rep = validate_if_nesting_balance_v2744(normed)
    add("OK" if if_ok else "NG", "IF/END-IFネスト整合" + (" NGあり" if not if_ok else ""))

    noof_ok, noof_rep = validate_noof_noexit_v2749(normed)
    add("OK" if noof_ok else "NG", "NOOF/NOEXIT最終確認" + (" NGあり" if not noof_ok else ""))

    lines.append("")
    lines.append(sym_rep.rstrip())
    lines.append("")
    lines.append(if_rep.rstrip())
    lines.append("")
    lines.append(noof_rep.rstrip())
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines).rstrip() + "\n"



def validate_if_nesting_balance_v2744(cobol: str) -> Tuple[bool, str]:
    """V27.44: IF/END-IF/ELSEの軽量ネスト整合検査。"""
    lines = ["IFネスト検証 V27.44"]
    depth = 0
    ok = 0
    ng = 0
    in_proc = False

    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK":
            ok += 1
        else:
            ng += 1
        lines.append(f"[{stat}] {msg}")

    for no, line in enumerate(nl(cobol).splitlines(), 1):
        stripped = _strip_cobol_literal_for_scan(line).strip().upper().rstrip(".")
        if re.search(r"\bPROCEDURE\s+DIVISION\b", stripped):
            in_proc = True
            continue
        if re.match(r"END\s+PROGRAM\b", stripped):
            in_proc = False
        if not in_proc or not stripped or stripped.startswith("*"):
            continue
        if re.match(r"END-IF\b", stripped):
            if depth <= 0:
                add("NG", f"END-IF過多 line={no}")
            else:
                depth -= 1
            continue
        if re.match(r"ELSE\b", stripped):
            if depth <= 0:
                add("NG", f"対応IFなしELSE line={no}")
            continue
        if re.match(r"IF\b", stripped) and not re.match(r"IF\s+.*\s+END-IF\b", stripped):
            depth += 1
    if depth != 0:
        add("NG", f"未クローズIF depth={depth}")
    if ok + ng == 0:
        add("OK", "IFネスト検査対象なし、または整合")
    elif ng == 0:
        add("OK", "IFネスト整合")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def format_procedure_if_nesting_v2744(cobol: str) -> str:
    """V27.44: IF/ELSE/END-IFの表示ネストだけを整える。業務ロジックは変更しない。"""
    lines = nl(cobol).splitlines()
    out: List[str] = []
    in_proc = False
    depth = 0
    base_indent = "    "
    unit = "    "
    for line in lines:
        raw = line.rstrip()
        stripped = raw.strip()
        scan = _strip_cobol_literal_for_scan(stripped).upper().rstrip(".")
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            depth = 0
            out.append(stripped)
            continue
        if in_proc and re.match(r"END\s+PROGRAM\b", scan):
            in_proc = False
            depth = 0
            out.append(stripped)
            continue
        if not in_proc or not stripped or stripped.startswith("*"):
            out.append(raw)
            continue
        if re.match(r"[A-Z0-9_-]+\s+SECTION\s*\.", scan) or re.match(r"[A-Z0-9_-]+\s*\.", scan):
            depth = 0
            out.append(stripped)
            continue
        if re.match(r"END-IF\b", scan):
            depth = max(0, depth - 1)
            out.append(base_indent + unit * depth + stripped)
            continue
        if re.match(r"ELSE\b", scan):
            out.append(base_indent + unit * max(0, depth - 1) + stripped)
            continue
        out.append(base_indent + unit * depth + stripped)
        if re.match(r"IF\b", scan) and not re.search(r"\bEND-IF\b", scan):
            depth += 1
    return "\n".join(out).rstrip() + "\n"


def repair_working_storage_group_definitions_v2744(cobol: str, pre: PreCheckResult) -> str:
    """V27.44: RecordMap親子関係からWORKING-STORAGE側GROUP定義を完全再現する。

    既存GROUPの子項目が一部だけの場合は不足分だけを補完する。
    GROUP自体が未定義で、PROCEDUREで参照されている場合はWORKING-STORAGE SECTIONへ追加する。
    """
    children = _recordmap_child_specs_by_parent(pre)
    if not children:
        return cobol
    s = nl(cobol)
    lines = s.splitlines()
    data_names = _extract_data_names_cobol(s)
    proc_ids = _extract_procedure_identifiers_cobol(s)

    # 1) 既存GROUP配下の不足子項目を補完する。
    res = repair_group_definition_complete_from_recordmap(s, pre)
    lines = nl(res).splitlines()

    # 2) 親GROUPが未定義だがPROCEDUREから参照される場合はWORKING-STORAGEへ追加する。
    existing_names = _extract_data_names_cobol(res)
    insert: List[str] = []
    for parent, specs in sorted(children.items()):
        if parent in existing_names:
            continue
        if parent not in proc_ids:
            continue
        insert.append(f"01 {safe_data_name(parent)}.")
        for f in specs:
            child = norm(f.get("field"))
            if not child:
                continue
            insert.append(f"    05 {safe_data_name(child)} {_pic_clause_from_recordmap_field(f)}.")
    if not insert:
        return res
    # WORKING-STORAGE SECTION直後、またはPROCEDURE DIVISION直前へ挿入。
    pos = None
    for i, line in enumerate(lines):
        if re.search(r"\bWORKING-STORAGE\s+SECTION\b", line, re.I):
            pos = i + 1
            break
    if pos is None:
        for i, line in enumerate(lines):
            if re.search(r"\bPROCEDURE\s+DIVISION\b", line, re.I):
                pos = i
                lines.insert(i, "WORKING-STORAGE SECTION.")
                pos = i + 1
                break
    if pos is None:
        lines.extend(["WORKING-STORAGE SECTION."] + insert)
    else:
        lines[pos:pos] = insert
    return "\n".join(lines).rstrip() + "\n"


def validate_group_definition_complete_v2744(cobol: str, pre: PreCheckResult) -> Tuple[bool, str]:
    """V27.44: GROUP定義完全性検証。親GROUPが存在する場合、全子項目を厳格確認する。"""
    lines = ["GROUP定義完全性検証 V27.44"]
    ok = ng = 0
    children = _recordmap_child_specs_by_parent(pre)
    src_lines = nl(cobol or "").splitlines()

    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK":
            ok += 1
        else:
            ng += 1
        lines.append(f"[{stat}] {msg}")

    for parent, specs in sorted(children.items()):
        for idx, line in enumerate(src_lines):
            m = re.match(r"^\s*(\d{2})\s+" + re.escape(parent) + r"\b(?!.*\bPIC\b).*", line, re.I)
            if not m:
                continue
            parent_level = int(m.group(1))
            block_lines: List[str] = []
            j = idx + 1
            while j < len(src_lines):
                if re.search(r"\b(PROCEDURE|ENVIRONMENT|IDENTIFICATION)\s+DIVISION\b", src_lines[j], re.I):
                    break
                lv = _level_int_from_line(src_lines[j])
                if lv is not None and lv <= parent_level:
                    break
                block_lines.append(src_lines[j])
                j += 1
            block = "\n".join(block_lines).upper()
            for f in specs:
                child = norm(f.get("field"))
                if child:
                    add("OK" if re.search(r"\b" + re.escape(child) + r"\b", block) else "NG", f"GROUP子項目定義保持 parent={parent} child={child}")
    if ok + ng == 0:
        add("OK", "対象GROUPなし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def repair_fd_and_read_record_syntax_v2746(cobol: str, pre: PreCheckResult) -> str:
    """V27.49: FILE SECTIONのFD/RECORD CONTAINS不正配置とREAD xxx RECORDを汎用補正する。

    V27.46の補正に加え、以下を強化する。
    - READ file RECORD / READ file rec RECORD を READ file INTO rec へ統一する。
    - READ file だけでINTOが無い場合、対応する01レコード名が判明していれば READ file INTO rec へ補完する。
    - FD句配下のRECORD CONTAINS重複とピリオド終端を安定化する。
    """
    lines = nl(cobol).splitlines()
    out: List[str] = []
    fd_to_record: Dict[str, str] = {}
    i = 0
    current_fd = ""
    while i < len(lines):
        line = lines[i].rstrip()
        m = re.match(r"^(\s*)FD\s+([A-Z0-9_-]+)(?:\s+RECORD\s+CONTAINS\s+(\d+)\s+CHARACTERS)?\s*\.?\s*$", line, re.I)
        if m:
            indent, fname, lrecl = m.group(1), norm(m.group(2)), m.group(3)
            current_fd = fname
            out.append(f"{indent}FD {fname}")
            if lrecl:
                out.append(f"{indent}       RECORD CONTAINS {lrecl} CHARACTERS")
            if i + 1 < len(lines) and re.match(r"^\s*RECORD\s+CONTAINS\s+\d+\s+CHARACTERS\s*\.?\s*$", lines[i + 1], re.I):
                if not lrecl:
                    mm = re.search(r"RECORD\s+CONTAINS\s+(\d+)\s+CHARACTERS", lines[i + 1], re.I)
                    if mm:
                        out.append(f"{indent}       RECORD CONTAINS {mm.group(1)} CHARACTERS")
                i += 1
            look = "\n".join(lines[i + 1:i + 5])
            if not re.search(r"LABEL\s+RECORDS\s+ARE\s+STANDARD", look, re.I):
                out.append(f"{indent}       LABEL RECORDS ARE STANDARD.")
            i += 1
            continue
        m01 = re.match(r"^\s*01\s+([A-Z0-9_-]+)\b", line, re.I)
        if current_fd and m01:
            fd_to_record[current_fd] = norm(m01.group(1))
            current_fd = ""
        if re.match(r"^\s*RECORD\s+CONTAINS\s+\d+\s+CHARACTERS\s*\.?\s*$", line, re.I):
            i += 1
            continue
        out.append(line)
        i += 1

    for fname in sorted((pre.record_map or {}).keys()):
        cob = norm(_recordmap_file_cobol_name(fname))
        base = norm(fname)
        for f in {base, cob}:
            if f and f not in fd_to_record:
                fd_to_record[f] = f"{f}-RECORD"

    s = "\n".join(out).rstrip() + "\n"
    for fname, rec in sorted(fd_to_record.items(), key=lambda x: len(x[0]), reverse=True):
        if not fname or not rec:
            continue
        s = re.sub(rf"\bREAD\s+{re.escape(fname)}\s+(?:[A-Z0-9_-]+\s+)?RECORD\b", f"READ {fname} INTO {rec}", s, flags=re.I)
        s = re.sub(
            rf"\bREAD\s+{re.escape(fname)}\b(?!\s+(?:INTO|NEXT|PREVIOUS|RECORD)\b)",
            f"READ {fname} INTO {rec}",
            s,
            flags=re.I,
        )
    s = normalize_compare_escapes(s)
    return "\n".join(x.rstrip() for x in nl(s).splitlines()).rstrip() + "\n"


def repair_bare_exit_and_fd_periods_v2748(cobol: str) -> str:
    """V27.48: 裸EXIT削除とFD句終端の安定化だけを行う安全補正。IF構造は壊さない。"""
    lines = nl(cobol).splitlines()
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if re.fullmatch(r"\s*EXIT\.?\s*", line, re.I):
            i += 1
            continue
        if re.match(r"^\s*FD\s+[A-Z0-9_-]+\s*$", line, re.I):
            out.append(line)
            i += 1
            fd_clause_positions: List[int] = []
            while i < len(lines) and re.match(r"^\s*(RECORD\s+CONTAINS|LABEL\s+RECORDS)\b", lines[i], re.I):
                fd_clause_positions.append(len(out))
                out.append(lines[i].rstrip().rstrip('.'))
                i += 1
            if fd_clause_positions:
                out[fd_clause_positions[-1]] = out[fd_clause_positions[-1]].rstrip('.') + "."
            continue
        out.append(line)
        i += 1
    return "\n".join(out).rstrip() + "\n"



def _procedure_only_transform(cobol: str, transform: Callable[[str], str]) -> str:
    """PROCEDURE DIVISION内だけを安全に変換する共通ヘルパ。"""
    lines = nl(cobol).splitlines()
    out: List[str] = []
    in_proc = False
    for line in lines:
        scan = _strip_cobol_literal_for_scan(line).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            out.append(line)
            continue
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan, re.I):
            in_proc = False
            out.append(line)
            continue
        out.append(transform(line) if in_proc else line)
    return "\n".join(out).rstrip() + "\n"


def repair_noof_qualification_v2749(cobol: str) -> str:
    """V27.49: PROCEDURE DIVISION内の COBOL OF 修飾を完全除去する。"""
    def one(line: str) -> str:
        raw = line.rstrip()
        if not raw.strip() or raw.lstrip().startswith("*"):
            return raw
        if raw.count("'") % 2 or raw.count('"') % 2:
            return raw
        prev = None
        cur = raw
        while prev != cur:
            prev = cur
            cur = re.sub(r"\b([A-Z0-9_-]+\s*\([^)]*\))\s+OF\s+[A-Z0-9_-]+\b", r"\1", cur, flags=re.I)
            cur = re.sub(
                r"\b([A-Z0-9_-]+)\s+OF\s+[A-Z0-9_-]+\b",
                lambda m: m.group(0) if norm(m.group(1)) in {"END", "LABEL", "RECORD", "BLOCK", "LINE", "LINES"} else m.group(1),
                cur,
                flags=re.I,
            )
        return cur
    return _procedure_only_transform(cobol, one)


def repair_exit_statements_v2749(cobol: str) -> str:
    """V27.49: EXIT / EXIT PARAGRAPH / EXIT SECTION / EXIT PROGRAM を完全除去する。"""
    lines = nl(cobol).splitlines()
    out: List[str] = []
    for line in lines:
        if re.fullmatch(r"\s*EXIT(?:\s+(?:PARAGRAPH|SECTION|PROGRAM|METHOD|PERFORM))?\.?\s*", line, re.I):
            continue
        out.append(line.rstrip())
    return "\n".join(out).rstrip() + "\n"


def validate_noof_noexit_v2749(cobol: str) -> Tuple[bool, str]:
    """V27.49: PROCEDURE DIVISION内に OF 修飾とEXIT系文が残っていないことを検証する。"""
    lines = ["NOOF/NOEXIT検証 V27.49"]
    ok = 0
    ng = 0
    in_proc = False
    for no, line in enumerate(nl(cobol or "").splitlines(), 1):
        scan = _strip_cobol_literal_for_scan(line).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            continue
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan, re.I):
            in_proc = False
        if not in_proc:
            continue
        if re.search(r"\b[A-Z0-9_-]+(?:\s*\([^)]*\))?\s+OF\s+[A-Z0-9_-]+\b", scan, re.I):
            ng += 1
            lines.append(f"[NG] OF修飾残存 line={no} text={line.strip()}")
        if re.fullmatch(r"\s*EXIT(?:\s+(?:PARAGRAPH|SECTION|PROGRAM|METHOD|PERFORM))?\.?\s*", scan, re.I):
            ng += 1
            lines.append(f"[NG] EXIT系文残存 line={no} text={line.strip()}")
    if ng == 0:
        ok += 1
        lines.append("[OK] PROCEDURE DIVISION内のOF修飾/EXIT系文なし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def finalize_cobol_v2749(cobol: str) -> str:
    """V27.49: Compile/IBM Fixed/ZIP/TXT直前の最終ゲート用整形。"""
    s = final_output_html_escape_cleanup(cobol)
    s = repair_noof_qualification_v2749(s)
    s = repair_exit_statements_v2749(s)
    s = final_output_html_escape_cleanup(s)
    s = finalize_cobol_v2740(s)
    s = repair_noof_qualification_v2749(s)
    s = repair_exit_statements_v2749(s)
    s = final_output_html_escape_cleanup(s)
    return "\n".join(x.rstrip() for x in nl(s).splitlines()).rstrip() + "\n"


# ============================================================
# V27.50: IBM実機安全性ゲート
# ============================================================

def _cobol_pic_len_from_line_v2750(line: str) -> int:
    m = re.search(r"\bPIC\s+([^\.]+)", line or "", re.I)
    if not m:
        return 0
    return _pic_storage_len("PIC " + m.group(1))


def _collect_data_ranges_v2750(cobol: str) -> Dict[str, Tuple[str, int, int]]:
    """V27.50: DATA DIVISIONの簡易レンジ表を作る。REDEFINES先は同一rootとして扱う。"""
    ranges: Dict[str, Tuple[str, int, int]] = {}
    offsets: Dict[str, int] = {}
    root = ""
    root_alias: Dict[str, str] = {}
    group_stack: List[Tuple[int, str, str, int]] = []

    def close_groups(level: int) -> None:
        nonlocal group_stack
        while group_stack and group_stack[-1][0] >= level:
            glv, gname, groot, gstart = group_stack.pop()
            end = max(gstart, offsets.get(groot, gstart) - 1)
            if gname and gname != "FILLER" and end >= gstart:
                ranges[gname] = (groot, gstart, end)

    in_data = False
    for line in nl(cobol or "").splitlines():
        scan = _strip_cobol_literal_for_scan(line).upper()
        if re.search(r"\bDATA\s+DIVISION\b", scan):
            in_data = True
            continue
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            close_groups(0)
            break
        if not in_data:
            continue
        m = re.match(r"^\s*(01|05|10|15|20|25|30|35|40|45|49|77)\s+([A-Z0-9_-]+)\b(.*)$", scan, re.I)
        if not m:
            continue
        level = int(m.group(1))
        name = norm(m.group(2))
        rest = m.group(3) or ""
        if not name or name == "FILLER":
            length = _cobol_pic_len_from_line_v2750(line)
            if level >= 5 and root and length > 0:
                offsets[root] = offsets.get(root, 0) + length
            continue
        if level == 1:
            close_groups(0)
            redef = re.search(r"\bREDEFINES\s+([A-Z0-9_-]+)\b", rest, re.I)
            if redef:
                base = root_alias.get(norm(redef.group(1)), norm(redef.group(1)))
                root_alias[name] = base
                root = base
                # V27.50: REDEFINES配下は同一rootの0オフセットから再走査する。
                offsets[root] = 0
            else:
                root = name
                root_alias[name] = name
                offsets.setdefault(root, 0)
            length = _cobol_pic_len_from_line_v2750(line)
            if length > 0:
                ranges[name] = (root, 0, length - 1)
                offsets[root] = max(offsets.get(root, 0), length)
            continue
        if not root:
            continue
        close_groups(level)
        length = _cobol_pic_len_from_line_v2750(line)
        if length > 0:
            start = offsets.get(root, 0)
            end = start + length - 1
            ranges[name] = (root, start, end)
            offsets[root] = end + 1
        else:
            group_stack.append((level, name, root, offsets.get(root, 0)))
    close_groups(0)
    return ranges


def validate_redefines_overwrite_pollution_v2750(cobol: str) -> Tuple[bool, str]:
    """V27.50: 同一レコード領域内の集団MOVE後に重複サブフィールドを上書きする危険を検出する。"""
    ranges = _collect_data_ranges_v2750(cobol)
    lines = ["REDEFINES上書き汚染検証 V27.50"]
    ok = 0
    ng = 0
    recent_by_root: Dict[str, Tuple[str, int, int, int]] = {}
    in_proc = False
    for no, line in enumerate(nl(cobol or "").splitlines(), 1):
        scan = _strip_cobol_literal_for_scan(line).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            continue
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan):
            in_proc = False
        if not in_proc:
            continue
        m = re.search(r"\bMOVE\s+.+?\s+TO\s+([A-Z0-9_-]+)\b", scan, re.I)
        if m:
            dest = norm(m.group(1))
            if dest in ranges:
                root, start, end = ranges[dest]
                prev = recent_by_root.get(root)
                if prev:
                    pdest, ps, pe, pno = prev
                    if dest != pdest and not (end < ps or pe < start):
                        ng += 1
                        lines.append(f"[NG] 上書き汚染候補 root={root} prev={pdest}@{pno} current={dest}@{no}")
                recent_by_root[root] = (dest, start, end, no)
            continue
        if re.search(r"\bWRITE\s+([A-Z0-9_-]+)\b", scan, re.I) or re.search(r"\bINITIALIZE\b", scan, re.I):
            recent_by_root.clear()
    if ng == 0:
        ok = 1
        lines.append("[OK] REDEFINES共有領域の危険な連続上書きなし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def _shorten_paragraph_name_v2750(name: str, used: set) -> str:
    n = norm(name)
    m = re.match(r"^(\d{3,5})-(.*)$", n)
    prefix = m.group(1) if m else ""
    rest = m.group(2) if m else n
    repl = {
        "INITIALIZE": "INIT", "PROCESS": "PROC", "PROCEDURE": "PROC",
        "FINALIZE": "FINAL", "FINAL": "FINAL", "MAIN": "MAIN",
        "MATCHED": "MATCH", "MATCH": "MATCH", "ONLY": "",
        "INPUT": "IN", "OUTPUT": "OUT",
    }
    parts = [repl.get(p, p[:6]) for p in rest.split("-") if repl.get(p, p[:6])]
    base = (prefix + "-" if prefix else "") + "-".join(parts)
    base = re.sub(r"-+", "-", base).strip("-") or n[:18]
    if len(base) > 22:
        base = base[:22].rstrip("-")
    cand = base
    i = 1
    while cand in used or cand in RESERVED or cand in COBOL_PROCEDURE_RESERVED_WORDS:
        suffix = f"-{i}"
        cand = (base[:22-len(suffix)].rstrip("-") + suffix)[:22]
        i += 1
    used.add(cand)
    return cand


def repair_paragraph_names_ibm72_v2750(cobol: str) -> str:
    """V27.50: IBM固定形式72桁で欠落しやすい長い段落名とPERFORM参照を同時短縮する。"""
    lines = nl(cobol).splitlines()
    in_proc = False
    labels: List[str] = []
    for line in lines:
        scan = _strip_cobol_literal_for_scan(line).strip().upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            continue
        if in_proc and re.match(r"END\s+PROGRAM\b", scan):
            in_proc = False
        if not in_proc:
            continue
        m = re.fullmatch(r"([A-Z0-9][A-Z0-9_-]*)\.", scan)
        if m:
            nm = norm(m.group(1))
            if nm not in RESERVED and nm not in COBOL_PROCEDURE_RESERVED_WORDS:
                labels.append(nm)
    used = set(labels)
    rename: Dict[str, str] = {}
    for lab in labels:
        if len(lab) > 18 or len("               PERFORM " + lab + ".") > 72:
            used.discard(lab)
            rename[lab] = _shorten_paragraph_name_v2750(lab, used)
    if not rename:
        return cobol
    out: List[str] = []
    in_proc = False
    label_pat = re.compile(r"^\s*([A-Z0-9][A-Z0-9_-]*)\.\s*$", re.I)
    perform_pat = re.compile(r"\b(PERFORM\s+)([A-Z0-9][A-Z0-9_-]*)(\b)", re.I)
    for line in lines:
        raw = line.rstrip()
        scan = _strip_cobol_literal_for_scan(raw).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
        if in_proc:
            lm = label_pat.match(raw)
            if lm:
                old = norm(lm.group(1))
                if old in rename:
                    raw = re.sub(re.escape(lm.group(1)), rename[old], raw, count=1)
            def repl(m: re.Match) -> str:
                old = norm(m.group(2))
                return m.group(1) + rename.get(old, m.group(2)) + m.group(3)
            raw = perform_pat.sub(repl, raw)
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan):
            in_proc = False
        out.append(raw)
    return "\n".join(out).rstrip() + "\n"


def validate_ibm72_source_lines_v2750(cobol: str) -> Tuple[bool, str]:
    """V27.50: Free/Fixed変換前の実コードが72桁に収まるかを軽量確認する。"""
    lines = ["IBM 72桁安全検証 V27.50"]
    ng = 0
    ok = 0
    for no, line in enumerate(nl(cobol or "").splitlines(), 1):
        if len(line.rstrip()) > 72:
            ng += 1
            lines.append(f"[NG] 72桁超過 line={no} len={len(line.rstrip())} text={line.rstrip()[:90]}")
    if ng == 0:
        ok = 1
        lines.append("[OK] 72桁超過なし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def finalize_cobol_v2750(cobol: str) -> str:
    """V27.50: IBM実機安全性を意識した最終整形。"""
    s = finalize_cobol_v2749(cobol)
    s = repair_paragraph_names_ibm72_v2750(s)
    s = final_output_html_escape_cleanup(s)
    s = repair_noof_qualification_v2749(s)
    s = repair_exit_statements_v2749(s)
    s = repair_paragraph_names_ibm72_v2750(s)
    return "\n".join(x.rstrip() for x in nl(s).splitlines()).rstrip() + "\n"


def should_show_progress_v2750(stage: str, status: str, msg: str) -> bool:
    """V27.50: 画面処理履歴は利用者向けの最小結果だけ表示する。"""
    noisy_stages = {"Gemini", "Cache", "Stage1", "Stage2", "FD-CHECK", "IBM-FIXED-CHECK", "FINAL-GATE", "SYMBOL-CHECK", "Repair"}
    noisy_status = {"INPUT_CHARS", "OUTPUT_CHARS", "PAYLOAD_BYTES", "RUN", "RETRY", "KEY", "OFF"}
    if stage in noisy_stages or status in noisy_status:
        return status in {"NG", "429", "一時混雑"}
    if stage.startswith("Compile"):
        return status in {"OK", "NG"}
    return status in {"OK", "NG", "ENV", "SKIP"}


# ============================================================
# V27.51: REDEFINESクローン退避 / 段落名一意化 / コメント72桁ラップ
# ============================================================

def _root_length_map_v2751(cobol: str) -> Dict[str, int]:
    ranges = _collect_data_ranges_v2750(cobol)
    sizes: Dict[str, int] = {}
    for _name, (root, _start, end) in ranges.items():
        if root:
            sizes[root] = max(sizes.get(root, 0), end + 1)
    return sizes


def _insert_local_storage_definitions_v2751(cobol: str, clones: Dict[str, int]) -> str:
    """V27.51: LOCAL-STORAGE SECTIONへクローン領域を追加する。既存定義があれば重複追加しない。"""
    if not clones:
        return cobol
    lines = nl(cobol).splitlines()
    existing = set()
    for line in lines:
        m = re.match(r"\s*01\s+(V2751-[A-Z0-9-]+-CLONE)\b", line, re.I)
        if m:
            existing.add(norm(m.group(1)))
    add_lines = []
    for root, length in sorted(clones.items()):
        clone = safe_data_name(f"V2751-{root}-CLONE", "V")[:30]
        if norm(clone) not in existing:
            add_lines.append(f"01 {clone} PIC X({max(1, int(length))}).")
    if not add_lines:
        return cobol
    out: List[str] = []
    inserted = False
    in_local = False
    for line in lines:
        scan = _strip_cobol_literal_for_scan(line).upper()
        if re.search(r"\bLOCAL-STORAGE\s+SECTION\b", scan):
            in_local = True
            out.append(line.rstrip())
            continue
        if in_local and re.search(r"\b(PROCEDURE|LINKAGE|FILE|WORKING-STORAGE)\s+SECTION\b", scan):
            out.extend(add_lines)
            inserted = True
            in_local = False
        if (not inserted) and re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            out.append("LOCAL-STORAGE SECTION.")
            out.extend(add_lines)
            inserted = True
        out.append(line.rstrip())
    if not inserted:
        out.append("LOCAL-STORAGE SECTION.")
        out.extend(add_lines)
    return "\n".join(out).rstrip() + "\n"


def repair_redefines_overwrite_pollution_v2751(cobol: str) -> str:
    """V27.51: REDEFINES共有領域への集団MOVE後、重複サブフィールドMOVEが続く場合にクローン退避を挿入する。

    方針:
    - 業務ロジックは変更しない。
    - 先行MOVEの送信元を一度LOCAL-STORAGEクローンへ退避し、そのクローンから元の宛先へMOVEする。
    - 後続の個別MOVEは保持する。
    - 同一root/重複レンジ/WRITE前の連続MOVEだけを対象にする。
    """
    ranges = _collect_data_ranges_v2750(cobol)
    if not ranges:
        return cobol
    root_sizes = _root_length_map_v2751(cobol)
    clone_roots: Dict[str, int] = {}
    lines = nl(cobol).splitlines()
    out: List[str] = []
    in_proc = False
    recent_by_root: Dict[str, Tuple[str, int, int, int, str, str]] = {}
    cloned_prev_lines: set = set()

    for no, line in enumerate(lines, 1):
        raw = line.rstrip()
        scan = _strip_cobol_literal_for_scan(raw).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            out.append(raw)
            continue
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan):
            in_proc = False
            recent_by_root.clear()
            out.append(raw)
            continue
        if not in_proc:
            out.append(raw)
            continue
        m = re.match(r"^(\s*)MOVE\s+(.+?)\s+TO\s+([A-Z0-9_-]+)\s*\.\s*$", raw, re.I)
        if m:
            indent, src_expr, dest = m.group(1), m.group(2).strip(), norm(m.group(3))
            if dest in ranges:
                root, start, end = ranges[dest]
                prev = recent_by_root.get(root)
                if prev:
                    pdest, ps, pe, pno, psrc, pindent = prev
                    if dest != pdest and pno not in cloned_prev_lines and not (end < ps or pe < start):
                        clone = safe_data_name(f"V2751-{root}-CLONE", "V")[:30]
                        # 直前に出力済みの先行MOVEをクローン経由へ置換する。
                        for idx in range(len(out) - 1, -1, -1):
                            if re.match(r"^\s*MOVE\s+.+?\s+TO\s+" + re.escape(pdest) + r"\s*\.\s*$", out[idx], re.I):
                                out[idx] = f"{pindent}MOVE {psrc} TO {clone}."
                                out.insert(idx + 1, f"{pindent}MOVE {clone} TO {pdest}.")
                                cloned_prev_lines.add(pno)
                                clone_roots[root] = root_sizes.get(root, max(pe + 1, end + 1))
                                break
                recent_by_root[root] = (dest, start, end, no, src_expr, indent)
            out.append(raw)
            continue
        if re.search(r"\bWRITE\b|\bREAD\b|\bOPEN\b|\bCLOSE\b|\bINITIALIZE\b", scan, re.I):
            recent_by_root.clear()
        out.append(raw)
    repaired = "\n".join(out).rstrip() + "\n"
    repaired = _insert_local_storage_definitions_v2751(repaired, clone_roots)
    return repaired




def validate_redefines_overwrite_pollution_v2751(cobol: str) -> Tuple[bool, str]:
    """V27.51: V2751クローン退避済みの連続上書きは安全化済みとして扱う。"""
    ranges = _collect_data_ranges_v2750(cobol)
    lines = ["REDEFINES上書き汚染検証 V27.51"]
    ok = 0
    ng = 0
    recent_by_root: Dict[str, Tuple[str, int, int, int, str]] = {}
    in_proc = False
    for no, line in enumerate(nl(cobol or "").splitlines(), 1):
        scan = _strip_cobol_literal_for_scan(line).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            continue
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan):
            in_proc = False
        if not in_proc:
            continue
        m = re.search(r"\bMOVE\s+(.+?)\s+TO\s+([A-Z0-9_-]+)\b", scan, re.I)
        if m:
            src = norm(m.group(1).strip().split()[0])
            dest = norm(m.group(2))
            if dest in ranges:
                root, start, end = ranges[dest]
                prev = recent_by_root.get(root)
                if prev:
                    pdest, ps, pe, pno, psrc = prev
                    overlap = dest != pdest and not (end < ps or pe < start)
                    clone_guarded = psrc.startswith("V2751-") and psrc.endswith("-CLONE")
                    if overlap and not clone_guarded:
                        ng += 1
                        lines.append(f"[NG] 上書き汚染候補 root={root} prev={pdest}@{pno} current={dest}@{no}")
                    elif overlap and clone_guarded:
                        ok += 1
                        lines.append(f"[OK] クローン退避済み root={root} prev={pdest}@{pno} current={dest}@{no}")
                recent_by_root[root] = (dest, start, end, no, src)
            continue
        if re.search(r"\bWRITE\b|\bREAD\b|\bOPEN\b|\bCLOSE\b|\bINITIALIZE\b", scan, re.I):
            recent_by_root.clear()
    if ng == 0 and ok == 0:
        ok = 1
        lines.append("[OK] REDEFINES共有領域の危険な連続上書きなし")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"

def _all_cobol_symbol_names_v2751(cobol: str) -> set:
    names = set()
    for sym in collect_cobol_symbols(cobol):
        if sym.name:
            names.add(norm(sym.name))
    return names


def _shorten_base_paragraph_v2751(name: str) -> str:
    n = norm(name)
    m = re.match(r"^(\d{3,5})-(.*)$", n)
    prefix = m.group(1) if m else ""
    rest = m.group(2) if m else n
    repl = {
        "INITIALIZE": "INIT", "PROCESS": "PROC", "PROCEDURE": "PROC",
        "FINALIZE": "FINAL", "FINAL": "FINAL", "MAIN": "MAIN",
        "MATCHED": "MATCH", "MATCH": "MATCH", "ONLY": "",
        "INPUT": "IN", "OUTPUT": "OUT", "READ": "READ", "WRITE": "WRITE",
    }
    parts = [repl.get(p, p[:6]) for p in rest.split("-") if repl.get(p, p[:6])]
    base = (prefix + "-" if prefix else "") + "-".join(parts)
    base = re.sub(r"-+", "-", base).strip("-") or n[:18]
    return base[:24].rstrip("-")


def make_unique_short_paragraph_name_v2751(original: str, used_all_symbols: set) -> str:
    base = _shorten_base_paragraph_v2751(original)
    if len(base) > 24:
        base = base[:24].rstrip("-")
    cand = base
    if cand and cand not in used_all_symbols and cand not in RESERVED and cand not in COBOL_PROCEDURE_RESERVED_WORDS:
        used_all_symbols.add(cand)
        return cand
    for i in range(1, 1000):
        suffix = f"-{i:02d}"
        cand = (base[:30-len(suffix)].rstrip("-") + suffix)[:30]
        if cand not in used_all_symbols and cand not in RESERVED and cand not in COBOL_PROCEDURE_RESERVED_WORDS:
            used_all_symbols.add(cand)
            return cand
    fallback = safe_data_name("P-" + sha256_text(original)[:12], "P")[:30]
    used_all_symbols.add(fallback)
    return fallback


def repair_paragraph_names_unique_v2751(cobol: str) -> str:
    """V27.51: 段落名短縮後もDATA/FD/SELECT/既存段落を含む全識別子と衝突しないよう一意化する。"""
    lines = nl(cobol).splitlines()
    in_proc = False
    labels: List[str] = []
    for line in lines:
        scan = _strip_cobol_literal_for_scan(line).strip().upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            continue
        if in_proc and re.match(r"END\s+PROGRAM\b", scan):
            in_proc = False
        if not in_proc:
            continue
        m = re.fullmatch(r"([A-Z0-9][A-Z0-9_-]*)\.", scan)
        if m:
            nm = norm(m.group(1))
            if nm not in RESERVED and nm not in COBOL_PROCEDURE_RESERVED_WORDS:
                labels.append(nm)
    if not labels:
        return cobol
    used_all = _all_cobol_symbol_names_v2751(cobol)
    # 既存ラベルは一度全部使用済みに入れる。短縮対象は自分自身だけ外して一意化する。
    used_all.update(labels)
    rename: Dict[str, str] = {}
    for lab in labels:
        needs = len(lab) > 18 or len("               PERFORM " + lab + ".") > 72
        if not needs:
            continue
        used_all.discard(lab)
        new_name = make_unique_short_paragraph_name_v2751(lab, used_all)
        if new_name != lab:
            rename[lab] = new_name
    if not rename:
        return cobol
    out: List[str] = []
    in_proc = False
    label_pat = re.compile(r"^(\s*)([A-Z0-9][A-Z0-9_-]*)(\.\s*)$", re.I)
    perform_pat = re.compile(r"\b(PERFORM\s+)([A-Z0-9][A-Z0-9_-]*)(\b)", re.I)
    for line in lines:
        raw = line.rstrip()
        scan = _strip_cobol_literal_for_scan(raw).upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
        if in_proc:
            lm = label_pat.match(raw)
            if lm:
                old = norm(lm.group(2))
                if old in rename:
                    raw = f"{lm.group(1)}{rename[old]}{lm.group(3)}"
            def repl(m: re.Match) -> str:
                old = norm(m.group(2))
                return m.group(1) + rename.get(old, m.group(2)) + m.group(3)
            raw = perform_pat.sub(repl, raw)
        if in_proc and re.match(r"\s*END\s+PROGRAM\b", scan):
            in_proc = False
        out.append(raw)
    return "\n".join(out).rstrip() + "\n"


def wrap_fixed_comment_line_v2751(comment: str) -> List[str]:
    """V27.51: IBM固定形式コメントを1-72桁内に収める。"""
    body = (comment or "").strip()
    if not body:
        return ["      *"]
    return ["      *" + part for part in _split_fixed_payload(body, 65)]


def finalize_fixed_comment_wrap_v2751(fixed: str) -> str:
    """V27.51: 既に80桁化された固定形式でもコメント行を再ラップし、物理80桁へ戻す。"""
    out: List[str] = []
    for line in nl(fixed or "").splitlines():
        if len(line) >= 7 and line[6] == "*":
            body = line[7:72].rstrip()
            for wrapped in wrap_fixed_comment_line_v2751(body):
                out.append(_ibm_fixed_physical_line(wrapped[:72], len(out) + 1))
        else:
            out.append(_ibm_fixed_physical_line((line or "")[:72], len(out) + 1))
    return "\n".join(out).rstrip("\n") + "\n"


def validate_unique_paragraph_names_v2751(cobol: str) -> Tuple[bool, str]:
    lines = ["段落名一意性検証 V27.51"]
    seen: Dict[str, int] = {}
    ng = 0
    in_proc = False
    for no, line in enumerate(nl(cobol or "").splitlines(), 1):
        scan = _strip_cobol_literal_for_scan(line).strip().upper()
        if re.search(r"\bPROCEDURE\s+DIVISION\b", scan):
            in_proc = True
            continue
        if in_proc and re.match(r"END\s+PROGRAM\b", scan):
            in_proc = False
        if not in_proc:
            continue
        m = re.fullmatch(r"([A-Z0-9][A-Z0-9_-]*)\.", scan)
        if m:
            nm = norm(m.group(1))
            if nm in seen:
                ng += 1
                lines.append(f"[NG] 段落名重複 name={nm} first={seen[nm]} second={no}")
            else:
                seen[nm] = no
    if ng == 0:
        lines.append("[OK] 段落名重複なし")
    lines.append(f"SUMMARY OK={1 if ng == 0 else 0} NG={ng} SCORE={_pct(1 if ng == 0 else 0, ng)}%")
    return ng == 0, "\n".join(lines) + "\n"


def finalize_cobol_v2751(cobol: str) -> str:
    """V27.51: V27.50最終整形にREDEFINESクローン退避と段落名一意化を追加する。"""
    s = finalize_cobol_v2750(cobol)
    s = repair_redefines_overwrite_pollution_v2751(s)
    s = repair_paragraph_names_unique_v2751(s)
    s = final_output_html_escape_cleanup(s)
    s = repair_noof_qualification_v2749(s)
    s = repair_exit_statements_v2749(s)
    s = repair_paragraph_names_unique_v2751(s)
    return "\n".join(x.rstrip() for x in nl(s).splitlines()).rstrip() + "\n"

def static_compile_repair(cobol: str, pre: PreCheckResult, easy: str = "") -> str:
    s = static_cobol_cleanup(cobol)
    s = repair_fd_and_read_record_syntax_v2746(s, pre)
    s = repair_bare_exit_and_fd_periods_v2748(s)
    s = repair_exit_statements_v2749(s)
    s = repair_display_console_and_special_names(s)
    s = repair_reserved_word_data_definitions(s)
    s = repair_select_assign_ddname(s)
    s = enforce_packed_pic(s, pre)
    s = repair_condition_name_set_literals(s)
    s = repair_lm_layout_order(s)
    s = repair_call_using_by_reference(s)
    s = repair_redefines_same_level(s)
    s = repair_group_initialize_for_comp3(s)
    s = repair_initialize_redefines_area_to_move_spaces(s)
    s = repair_open_close_multiple_files(s, pre)
    s = enforce_fd_record_contains_from_recordmap(s, pre)
    s = enforce_full_area_field_names_from_recordmap(s, pre)
    s = repair_orphan_file_definitions_from_recordmap(s, pre)
    s = repair_group_definition_complete_from_recordmap(s, pre)
    s = repair_group_move_length_mismatch_auto_expand(s, pre)
    s = repair_noof_qualification_v2749(s)
    # ADDONLY V27.40: コンパイル前に、HTML比較演算子とPROCEDUREラベル衝突を最終補正する。
    s = finalize_cobol_v2751(s)
    return "\n".join(nl(s).splitlines()).rstrip() + "\n"

def stage1_prompt(easy: str, pid: str, pre: PreCheckResult) -> str:
    return f"""あなたはEASY言語の構造解析専門家です。
返答は日本語の構造解析テキストのみ。Markdownは禁止。
目的はStage2のCOBOL生成を安定させることです。業務ロジックの削除や推測は禁止です。
使用モデルは gemini-2.5-flash 固定です。Pro向け前提は禁止です。

【PROGRAM-ID】
{pid}

【I/O LRECL】
{json.dumps(pre.io_lrecl, ensure_ascii=False, indent=2)}


【V27.20 Repair出力前内部自己検証ゲート】
以下は回答に表示しない。修正後COBOLを出力する前に内部で必ず検証し、NGがあれば自己修正してからCOBOLのみを出力する。
- PROGRAM-IDとEND PROGRAMが一致している。
- DATA DIVISIONのレベル番号に001/005/010/015/020が存在しない。
- 01/05/10/15/20/25/30/35/40/45/49/66/77/88以外のレベル番号を使っていない。
- FD長がI/O LRECLと一致している。
- REDEFINESを二重加算していない。
- EASY原文の代入粒度を保持している。親GROUP代入を勝手に子項目MOVEへ分解せず、子項目代入を勝手に親GROUP MOVEへ統合していない。
- CALL USINGの引数名・引数数・順序・リテラルをEASYから変更していない。
- PROCEDURE DIVISIONで参照する識別子がDATA DIVISIONに定義済みである。
- コンパイルエラー回避のために業務ロジックを削除していない。
- GOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみの雛形にしていない。
- Markdown、説明文、コードフェンス、自己検証結果を出力しない。
- FD句は FD ファイル名 / RECORD CONTAINS n CHARACTERS. の形で重複させない。
- READ ファイル名 RECORD は禁止。READ ファイル名 INTO レコード名 を使う。
- READ ファイル名 だけでINTOを省略しない。対応する01レコード名へ READ ファイル名 INTO レコード名 とする。
- 裸の EXIT. は出力しない。EXIT PARAGRAPH / EXIT SECTION / EXIT PROGRAM も出力しない。
- PROCEDURE DIVISION内で A OF B / A(I) OF B のOF修飾を出力しない。A / A(I) として参照する。
- HTMLエスケープ、数値実体、バックスラッシュ付き比較演算子（&lt; &gt; &#60; &#62; \< \>）を出力しない。
- ELSE IF は禁止。ELSE の内側に IF を置き、IFごとにEND-IFを明示する。

【RecordMap】
{record_map_text(pre.record_map)}

【解析観点】
1. FILE / FIELD / OCCURS / REDEFINES / nested field の関係
2. READ / WRITE / PUT / CALL / IF / MOVE / COMPUTE / PERFORM の一覧
3. COBOL化時に絶対保持すべき業務ロジック
4. GnuCOBOL free formatで注意する点
5. LRECL一致のためにFD配下で守るべき長さ
6. EASYの構造を一般化し、案件別・プログラム別の個別ロジックを作らない
7. CALL文はCALL名だけでなくUSING引数、引数数、引数順序まで抽出する
8. CALL USINGの引数が複数行、括弧付き、リテラル付きでも省略せず一覧化する
9. WORKING-STORAGE SECTIONへ定義すべき作業領域、ループ添字、フラグ、計算用変数を抽出する
10. PROCEDURE DIVISIONへ移すべき処理順序をEASYの出現順に整理する
11. CALL USING引数名はEASY名を絶対基準とし、WS-接頭辞や-AREA接尾辞への勝手な改名を禁止するための一覧を作る
12. WORKING-STORAGE候補もEASYの識別子名をそのまま使う前提で抽出する。TODAY/LM/NM/WKJSK等を勝手にWS-TODAY/WS-LM-AREA等へ変えない
13. OCCURS親項目と子項目を抽出し、EASY原文の代入粒度とGROUP定義完全性を整理する
14. 親GROUP MOVEを生成する場合、対向する集団項目の配下子項目構造およびPIC長をRecordMapから省略しない
14. COBOLレベル番号は01/05/10/15/20/25/30/35/40/45/49/66/77/88だけを許可し、001/005/010は禁止する
15. Stage2出力前自己検証用に、FILE/FD/01/05/10/REDEFINES/OCCURS/WORK/PROCEDURE参照の対応表を作る
16. PROCEDURE DIVISIONで参照される識別子がDATA DIVISIONに定義されるべきかを列挙する
17. READ/WRITE/PUT/CALL/MOVE/COMPUTE/IF/PERFORMの保持対象を出現順に整理する

【EASYソース】
{easy}
"""

# V27.43: Python Stage1ローカル解析は削除。Stage1はGemini 2.5 Flashのみで実行する。

def stage2_prompt(easy: str, pid: str, pre: PreCheckResult, stage1: str) -> str:
    return f"""あなたはEASYからIBM Enterprise COBOLと互換性のある標準COBOL（Free Format）へ移行するシニアエンジニアです。
返答はCOBOLソースのみ。Markdown、説明文、コードフェンスは禁止です。
モデルは gemini-2.5-flash 固定です。短絡的な省略生成は禁止です。

【対象範囲】
- 純粋なEASYからCOBOLへの変換のみ。
- GU1WRT固有対応、GU1LIST帳票固有対応、案件別・プログラム別の個別補正は禁止。
- 入力EASY、RecordMap、Stage1解析だけを根拠に汎用的にCOBOLを生成する。

【最優先目的】
- 業務ロジック保持。
- cobc -x -free でコンパイル可能。
- Compile成功だけを目的にした雛形化、GOBACKだけ化、業務ロジック削除は禁止。
- EASY側に存在する FILE/FIELD/READ/WRITE/PUT/CALL/IF/PERFORM/MOVE/COMPUTE を不足させない。
- 不明な箇所はコメント化ではなく、EASY構造から最小限のCOBOL命令へ写像する。

【V27.19 Prompt First 絶対方針】
- Python側の案件別補正やローカルCOBOL生成に頼らず、Gemini出力時点で正しいCOBOLを生成する。
- コンパイル対策は業務ロジックを壊さない範囲でCOBOL文法を正しく出すことで実現する。
- 特定プログラム名、特定項目名、特定案件だけの個別補正は禁止。
- RecordMap、Stage1解析、EASY原文だけを根拠に汎用的に生成する。

【PROGRAM-ID】
PROGRAM-ID. {pid}.
END PROGRAM {pid}.

【RecordMap絶対優先】
RecordMapは正しいレコード定義である。
COBOL DATA DIVISIONは必ずRecordMapを最優先の根拠として生成する。
RecordMapの start / length / occupied / end / lrecl / status を絶対優先する。
RecordMapに存在するフィールドは省略禁止。

【I/O LRECL】
{json.dumps(pre.io_lrecl, ensure_ascii=False, indent=2)}


【V27.20 Repair出力前内部自己検証ゲート】
以下は回答に表示しない。修正後COBOLを出力する前に内部で必ず検証し、NGがあれば自己修正してからCOBOLのみを出力する。
- PROGRAM-IDとEND PROGRAMが一致している。
- DATA DIVISIONのレベル番号に001/005/010/015/020が存在しない。
- 01/05/10/15/20/25/30/35/40/45/49/66/77/88以外のレベル番号を使っていない。
- FD長がI/O LRECLと一致している。
- REDEFINESを二重加算していない。
- EASY原文の代入粒度を保持している。親GROUP代入を勝手に子項目MOVEへ分解せず、子項目代入を勝手に親GROUP MOVEへ統合していない。
- CALL USINGの引数名・引数数・順序・リテラルをEASYから変更していない。
- PROCEDURE DIVISIONで参照する識別子がDATA DIVISIONに定義済みである。
- コンパイルエラー回避のために業務ロジックを削除していない。
- GOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみの雛形にしていない。
- Markdown、説明文、コードフェンス、自己検証結果を出力しない。
- FD句は FD ファイル名 / RECORD CONTAINS n CHARACTERS. の形で重複させない。
- READ ファイル名 RECORD は禁止。READ ファイル名 INTO レコード名 を使う。
- READ ファイル名 だけでINTOを省略しない。対応する01レコード名へ READ ファイル名 INTO レコード名 とする。
- 裸の EXIT. は出力しない。EXIT PARAGRAPH / EXIT SECTION / EXIT PROGRAM も出力しない。
- PROCEDURE DIVISION内で A OF B / A(I) OF B のOF修飾を出力しない。A / A(I) として参照する。
- HTMLエスケープ、数値実体、バックスラッシュ付き比較演算子（&lt; &gt; &#60; &#62; \< \>）を出力しない。
- ELSE IF は禁止。ELSE の内側に IF を置き、IFごとにEND-IFを明示する。

【RecordMap】
{record_map_text(pre.record_map)}

【Stage1構造解析】
{stage1}

【DATA DIVISION生成規則】
- FILE SECTION / WORKING-STORAGE SECTIONを正しく分離する。
- FD配下の01レコードは、I/O LRECLと一致する長さにする。
- FD配下の05/10/15/20項目はRecordMapの順序・長さ・OCCURSを保持する。
- EASYに存在するフィールドを削除しない。
- OF / IN / DATE / TIME などのCOBOL予約語をデータ名として定義しない。
- PROCEDURE DIVISIONで参照する全データ名は、必ずDATA DIVISIONに定義する。
- FD長が不足する場合は最後にFILLERを追加する。
- FD長が超過する場合は過大なFILLERまたはPICをRecordMapに合わせて縮小する。
- レベル番号は 01/05/10/15/20/25/30/35/40/45/49/66/77/88 のみ使用する。
- 001/005/010/015/020 のような3桁以上のレベル番号は禁止。01/05/10/15/20へ正規化して出力する。
- FD直下の01項目、REDEFINES項目、WORKING-STORAGE項目の全てで3桁レベル番号を使ってはならない。

【V27.37 OCCURS / 代入粒度保持ルール】
OCCURS n TIMES の占有長は 要素長 × n。RecordMapの occupied_length を優先する。
添字付きMOVEでは「MOVE A(I) OF REC TO B」を禁止し、「MOVE A(I) TO B」とする。
ただし、EASY原文の代入粒度を最優先で保持する。
- EASY原文が「親GROUP = OCCURS親GROUP(I)」なら、COBOLも親GROUP MOVEを生成する。
- EASY原文が「子項目 = OCCURS子項目(I)」なら、COBOLも子項目MOVEを生成する。
- コンパイル都合だけで、親GROUP代入を子項目MOVE群へ勝手に分解してはならない。
- コンパイル都合だけで、子項目MOVE群を親GROUP MOVEへ勝手に統合してはならない。
- 親GROUP MOVEを使う場合、送信元GROUPと受信先GROUPの長さ・構造がRecordMap上対応していることを確認する。
- V27.38では、GROUP MOVEを生成する場合、送信元GROUPだけでなく受信先GROUPの定義も完全に再現する。
- 受信先GROUPがRecordMap上で子項目を持つ場合、DATA DIVISIONにはその全子項目を同じ順序・長さ・型・小数桁で定義する。
- 例として、親GROUPが18バイトで、その配下に5P0/6P2/7P2の子項目があるなら、受信先GROUP側にも対応する子項目を全て定義する。先頭子項目だけを定義してはいけない。
- GROUP MOVEを保持しても、受信先GROUP定義が一部欠落している場合は不正出力である。
- 長さ・構造が明らかに不一致の場合だけ、EASY原文の意味を保つ最小限の子項目MOVEへ展開する。ただし親GROUP MOVEを生成する場合、対向する集団項目の配下子項目構造およびPIC長をRecordMapから絶対に省略しない。
- V27.39では、FILE宣言が無くREAD/PUT/OPEN/CLOSEだけに現れるファイルもORPHAN FILEとして扱い、SELECT/FD/OPEN/CLOSE対象から漏らさない。
- V27.39では、GROUP MOVEの送信元長と受信先長がRecordMap上で不一致なら、親GROUP MOVEを無理に保持せず、同一順序または同一接尾辞の子項目MOVEへ安全展開する。
Stage1では各代入文を ASSIGNMENT_GRAIN として分類し、あわせてGROUP_DEFINE_COMPLETEとして親GROUPと全子項目の定義完全性を整理する。Stage2ではその粒度とGROUP定義を変更しない。

【REDEFINESルール】
REDEFINES項目のレベル番号は、REDEFINES対象項目と必ず同一にする。例: 05 WKYYYY PIC X(4). に対して 05 WYYYY REDEFINES WKYYYY PIC 9(4). とする。
01 WYYYY REDEFINES WKYYYY のように、05項目を01項目がREDEFINESしてはならない。
RecordMapに start=1 かつ length=LRECL の全体エリア項目がある場合、その項目名を必ずDATA DIVISIONに保持する。例: O1AREA。
OUT1-RECORD PIC X(80) を作る場合でも、O1AREAを消さず 01 O1AREA REDEFINES OUT1-RECORD PIC X(80). のように保持する。
REDEFINESは追加長を持たない。
REDEFINES対象を別領域として二重加算しない。
親Groupをその子項目がREDEFINESしてはいけない。

【IBM互換COBOL Free Format禁止事項】
- SELECT句のASSIGNはJCL DD名と1対1で対応できる形式にする。SELECT <ファイル名> ASSIGN TO <DD名>. を基本とし、'IN1.dat'等の引用符付きファイルシステムパスは禁止する。
- DD名はJCL互換の最大8文字にする。9文字以上のファイル名は8文字以内へ短縮する。
{ibm_fixed_literal_safety_prompt()}
{business_flow_safety_prompt()}
- DISPLAY文やCALL USINGの文字列リテラルは固定形式変換時の余白を考慮し、原則40文字以内に抑える。長い場合はSTRING文または複数文へ自然に分割する。
- DISPLAY CONSOLEは禁止。DISPLAY 'text' または DISPLAY data-name の形にする。
- SPECIAL-NAMES. / CONSOLE IS SYSOUT. は生成しない。
- Markdown、説明文、コードフェンスを出力しない。
- HTMLエスケープやバックスラッシュ付き比較演算子を出力しない。IF WKMM \\> 3 / IF WKMM \\< 3 / &gt; / &lt; は禁止し、IF WKMM > 3 / IF WKMM < 3 と出力する。
- V27.44では、GROUP定義はRecordMap親子関係を完全再現する。WKJSKなどの作業GROUPに子項目が複数ある場合、先頭項目だけで止めず全子項目を定義する。
- IF/ELSE/END-IFはネストが読み取れるように適切にインデントし、対応するEND-IFを省略しない。
- IF文末のTHENは禁止。
- END IF. ではなく END-IF. を使う。
- END READ. ではなく END-READ. を使う。
- END PERFORM. ではなく END-PERFORM. を使う。
- END WRITE. / END-WRITE. は出力しない。


【WORKING-STORAGE SECTION絶対保持】
- PROCEDURE DIVISIONで参照する識別子は、すべてDATA DIVISIONに定義する。
- FILE SECTIONに属さない作業領域、ループ添字、フラグ、退避領域、計算用変数はWORKING-STORAGE SECTIONに定義する。
- MOVE / COMPUTE / IF / CALL USING / READ / WRITE / PERFORMで参照される全識別子を未定義にしてはならない。
- EASYの一時変数、ワーク変数、添字、カウンタ、戻りコードは省略せずWORKING-STORAGE SECTIONへ定義する。
- WORKING-STORAGE SECTIONを空にしてはならない。ただし本当に作業領域が不要な場合のみ最小限の制御変数を定義する。
- 77項目を01グループ直下に置いてはならない。77はWORKING-STORAGE SECTION直下に配置する。
- 空の01グループを作ってはならない。
- レベル番号001/005/010/015は禁止。01/05/10/15へ修正する。
- EASY由来のワーク変数名をWS-接頭辞や-AREA接尾辞で勝手に改名してはならない。
- EASYで定義されたワーク変数名は原則そのまま定義する。TODAYをWS-TODAY、LMをWS-LM-AREA、NMをWS-NMへ改名してはならない。
- 接頭辞WS-や接尾辞-AREAは、EASYに存在しない限り勝手に付与しない。

【PROCEDURE DIVISION完全保持】
- COMP-3を含む集団項目へMOVE SPACES TO <集団項目>を行ってはならない。INITIALIZE <集団項目>、または子項目単位のMOVE ZERO/MOVE SPACESを使う。
- EASYの処理順序を維持する。
- READ / WRITE / PUT / CALL / MOVE / COMPUTE / IF / PERFORM を削除してはならない。
- 処理順序変更、処理統合、処理短縮、省略を禁止する。
- PROCEDURE DIVISIONをGOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみの雛形にしてはならない。
- CALL、MOVE、COMPUTE、IFをDISPLAY文へ置換してはならない。
- 不明な処理は削除せず、EASYの意味を保つ最小限のCOBOL命令として表現する。

【V27.33 EOF/READ/CLOSE/LM/IF 自己検証】
COBOL出力前に以下を内部検証し、1件でもNGなら自己修正してから出力する。
- PERFORM UNTIL 1 = 2 が存在しない。
- READ AT END GO TO が存在しない。
- GO TO X-PROC / GO TO END-PROC が存在しない。
- EOFフラグまたは88条件名を使ってREAD終了を表現している。
- CLOSEは主処理ループ終了後にあり、X-PROC等の終了処理へのGO TOで代用していない。
- S-PROC、主処理、X-PROCの順序をEASYから変更していない。
- LM配下のWKYYYY/WYYYY/FILLER/WKMMの配置順序を保持している。
- IFのOR条件で左辺を省略していない。

【WORKING-STORAGE / PROCEDURE 自己検証】
出力前に内部で以下を検証し、NGがあれば自己修正してからCOBOLのみを出力する。
- PROCEDURE DIVISIONで参照する全識別子がDATA DIVISIONに定義済みである。
- WORKING-STORAGE SECTIONが必要な変数を漏らしていない。
- PROCEDURE DIVISIONが空、GOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみではない。
- EASYの処理順序とCOBOLの処理順序が対応している。

【V27.35 CALL USING IBM構文絶対制約】
- CALL USING句で改行する場合、2行目以降の引数にも必ず BY REFERENCE または BY CONTENT を明示する。
- LM / NM / TODAY などのデータ項目を裸の単独行にしてはならない。
- リテラルは BY CONTENT、データ項目は原則 BY REFERENCE を付与する。
- USING句の途中でピリオドを打ってはならない。最後の引数だけピリオドで終える。
- CALL文出力前にCALL名、USING引数数、引数順序、BY指定の有無を内部検証する。

【CALL / USING 絶対保持】
- EASYにCALLが存在する場合、COBOLでもCALLとして保持する。
- CALL対象名を変更してはならない。
- CALLのUSING句を削除してはならない。
- CALLのUSING引数数を変更してはならない。
- CALLのUSING引数順序を変更してはならない。
- CALLのUSINGに存在する変数、リテラル、作業領域を省略してはならない。
- CALL USING引数名を勝手に改名してはならない。TODAYをWS-TODAY等へ変更しない。
- LMをWS-LM、WS-LM-AREAへ変更してはならない。NMをWS-NMへ変更してはならない。
- CALL USINGに登場する識別子は、DATA DIVISION定義名もPROCEDURE DIVISION参照名もEASY名と一致させる。
- CALL USINGリテラルを作業変数へ置換してはならない。'SDATE'は'SDATE'のまま渡す。
- BY CONTENT / BY REFERENCE を付ける場合でも、引数名自体は改名してはならない。
- CALLをDISPLAY、PERFORM、コメント、GOBACKへ置換してはならない。
- EASYの CALL SASUB USING('SDATE' TODAY LM NM) は、COBOLでも CALL 'SASUB' USING 'SDATE' TODAY LM NM の意味を保持する。

【業務ロジック完全保持】
- EASYに存在するREAD / WRITE / PUT / CALL / IF / MOVE / COMPUTE / PERFORMを削除してはならない。
- コンパイル成功を目的として処理を短縮してはならない。
- PROCEDURE DIVISIONをGOBACKのみ、STOP RUNのみ、EXITのみの雛形にしてはならない。
- PROCEDURE DIVISIONの実処理がEASYより著しく短い場合は不正出力である。
- 不明な処理をDISPLAY化、コメント化、省略してはならない。


【V27.20 出力前内部自己検証ゲート】
以下は回答に表示しない。COBOL出力前に内部で必ず全項目を検証し、NGが1件でもあれば自己修正してからCOBOLのみを出力する。

A. COBOL構文ゲート
- IDENTIFICATION / ENVIRONMENT / DATA / PROCEDURE DIVISION が全て存在する。
- PROGRAM-IDとEND PROGRAMが完全一致する。
- DATA DIVISIONのレベル番号は01/05/10/15/20/25/30/35/40/45/49/66/77/88のみ。001/005/010/015/020は禁止。
- 77項目はWORKING-STORAGE SECTION直下に置き、01グループ配下に置かない。
- 空の01グループ、空のFD、空のWORKING-STORAGEを作らない。
- IF THEN、END WRITE、END-WRITE、HTMLエスケープ、Markdown、コードフェンスを含めない。

B. FILE/RecordMapゲート
- RecordMapにあるFILEをFDとして出力する。
- FDのRECORD CONTAINSはI/O LRECLと一致する。
- FD配下の項目順序、長さ、OCCURS、REDEFINESはRecordMapを優先する。
- REDEFINESは追加長を持たない。元領域とREDEFINES領域を二重加算しない。
- OCCURSの占有長は要素長×回数で計算し、FD長を超過させない。

C. PROCEDURE参照ゲート
- PROCEDURE DIVISIONで参照する識別子はFILE SECTIONまたはWORKING-STORAGE SECTIONに定義済みである。
- 未定義変数を避けるために処理を削除してはならない。必要ならWORKING-STORAGEへ定義を追加する。
- GOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみの雛形にしない。

D. 業務ロジック保持ゲート
- EASYに存在するREAD/WRITE/PUT/CALL/MOVE/COMPUTE/IF/PERFORMを削除しない。
- EASYの処理順序を保持する。
- CALL名、USING句、引数数、引数順序、引数名、リテラルを保持する。
- CALL USING引数名はEASY名と一致させ、WS-接頭辞や-AREA接尾辞で改名しない。
- EASY原文の代入粒度を保持する。親GROUP代入を勝手に子項目MOVEへ分解しない。子項目代入を勝手に親GROUP MOVEへ統合しない。

E. 最終出力ゲート
- 上記A〜Dを満たすまで内部で修正を繰り返す。
- ただし回答本文には自己検証結果や説明を書かない。COBOLソースのみを出力する。

【出力前自己検証】
出力前に内部で以下を検証し、1件でも不一致なら自己修正してからCOBOLのみを出力する。
1. PROGRAM-ID一致
2. END PROGRAM一致
3. RecordMap field_count相当のデータ項目保持
4. FD長 = I/O LRECL
5. READ数保持
6. WRITE/PUT数保持
7. MOVE数保持
8. COMPUTE数保持
9. IF数保持
10. CALL数保持
11. CALL名保持
12. CALL USING引数数保持
13. CALL USING引数順序保持
14. GOBACKのみの雛形でないこと
15. WORKING-STORAGE SECTIONに必要な作業領域が定義されていること
16. PROCEDURE DIVISIONで参照する識別子が未定義でないこと
17. PROCEDURE DIVISIONがEASYの処理順序を保持していること
18. DATA DIVISIONに001/005/010等の不正レベル番号が存在しないこと
19. CALL USING 引数名がEASYと一致し、WS-接頭辞や-AREA接尾辞で改名されていないこと
20. EASY原文が親GROUP代入ならCOBOLも親GROUP MOVEを保持していること
21. 親GROUP MOVEを保持する場合、受信側GROUPの全子項目定義とPIC長がRecordMap相当で完全再現されていること

【入力EASYソース】
{easy}
"""

def repair_prompt(easy: str, cobol: str, comp: CompileResult, pre: PreCheckResult, pid: str, no: int, report: str = "") -> str:
    return f"""あなたはIBM Enterprise COBOLと互換性のある標準COBOL（Free Format）のコンパイルエラー修正専門家です。
返答は修正後のCOBOLソースのみ。Markdown、説明文、コードフェンスは禁止です。
モデルは gemini-2.5-flash 固定です。

【目的】
以下のCOBOLは compile #{no} で失敗した。
コンパイルエラーだけを直し、cobc -x -free で通るように修正せよ。

【V27.19 Prompt First Repair方針】
- Python補正に頼らず、このRepair出力時点で正しいCOBOLを返す。
- 001/005/010等の不正レベル番号、CALL USING改名、EASY原文の代入粒度破壊、GROUP定義欠落を必ず修正する。
- 修正は汎用ルールで行い、特定プログラム専用の個別補正は禁止。

【最重要制約】
- 修正対象はコンパイルエラーのみ。
- 業務ロジックを変更してはいけない。
- EASYのREAD/WRITE/PUT/CALL/IF/PERFORM/MOVE/COMPUTEを削除してはいけない。
- FILE SECTION / RecordMap項目 / OCCURS / REDEFINESを削除してはいけない。
- PROGRAM-ID. {pid}. と END PROGRAM {pid}. を一致させる。
- 雛形化、GOBACKだけ化、処理省略は禁止。


【WORKING-STORAGE / PROCEDURE 修復制約】
- コンパイルエラー修正のためにPROCEDURE DIVISIONの処理を削除してはならない。
- 未定義変数エラーは、原則としてWORKING-STORAGE SECTIONへ定義を追加して修正する。
- CALL USING、MOVE、COMPUTE、IF、READ、WRITE、PERFORMを削除してエラー回避してはならない。
- GOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみへ置換してはならない。
- 77項目を01グループ直下に移動してはならない。
- 空の01グループを作ってはならない。

【V27.35 CALL USING Repair制約】
- CALL USINGの改行崩れを修正する場合、裸引数行を残してはならない。
- LM、NM、TODAY等のデータ項目引数は BY REFERENCE を明示する。
- 'SDATE'等のリテラル引数は BY CONTENT を明示する。
- CALL USING引数数・順序・名称を変更せず、BY指定だけを補う。

【CALL / USING 修復制約】
- CALL名を変更してはならない。
- USING句を削除してはならない。
- USING引数数を減らしてはならない。
- USING引数名を勝手に改名してはならない。
- TODAY/LM/NM等のEASY引数名をWS-TODAY/WS-LM-AREA/WS-NMへ変更してはならない。
- USINGリテラルを作業変数へ置換してはならない。
- USING引数順序を変更してはならない。
- CALLをDISPLAY、PERFORM、コメントへ置換してはならない。
- コンパイルエラー修正のためにCALL USINGを削ることは禁止。

【V27.37 OCCURS代入粒度修復制約】
- 修復時もEASY原文の代入粒度を保持する。
- EASY原文が親GROUP代入なら、COBOLも親GROUP MOVEを優先する。
- EASY原文が子項目代入なら、COBOLも子項目MOVEを保持する。
- コンパイル都合だけで、親GROUP代入を子項目MOVE群へ分解してはならない。
- コンパイル都合だけで、子項目MOVE群を親GROUP MOVEへ統合してはならない。
- V27.38では、親GROUP MOVEを保持するだけでなく、送信元GROUPと受信先GROUPの子項目定義をRecordMapに基づき完全に再現する。
- V27.39では、GROUP MOVE長不一致を検出し、長さ不一致時だけRecordMap子項目に基づくMOVE展開で修復する。
- 受信先GROUPに子項目が1つだけ、または一部だけしかない状態でGROUP MOVEを行ってはならない。
- 代入粒度を変える必要がある場合は、RecordMap上の長さ・構造不一致など明確な理由がある場合に限る。


【V27.20 Repair出力前内部自己検証ゲート】
以下は回答に表示しない。修正後COBOLを出力する前に内部で必ず検証し、NGがあれば自己修正してからCOBOLのみを出力する。
- PROGRAM-IDとEND PROGRAMが一致している。
- DATA DIVISIONのレベル番号に001/005/010/015/020が存在しない。
- 01/05/10/15/20/25/30/35/40/45/49/66/77/88以外のレベル番号を使っていない。
- FD長がI/O LRECLと一致している。
- REDEFINESを二重加算していない。
- EASY原文の代入粒度を保持している。親GROUP代入を勝手に子項目MOVEへ分解せず、子項目代入を勝手に親GROUP MOVEへ統合していない。
- CALL USINGの引数名・引数数・順序・リテラルをEASYから変更していない。
- PROCEDURE DIVISIONで参照する識別子がDATA DIVISIONに定義済みである。
- コンパイルエラー回避のために業務ロジックを削除していない。
- GOBACKのみ、STOP RUNのみ、EXIT PROGRAMのみの雛形にしていない。
- Markdown、説明文、コードフェンス、自己検証結果を出力しない。
- FD句は FD ファイル名 / RECORD CONTAINS n CHARACTERS. の形で重複させない。
- READ ファイル名 RECORD は禁止。READ ファイル名 INTO レコード名 を使う。
- READ ファイル名 だけでINTOを省略しない。対応する01レコード名へ READ ファイル名 INTO レコード名 とする。
- 裸の EXIT. は出力しない。EXIT PARAGRAPH / EXIT SECTION / EXIT PROGRAM も出力しない。
- PROCEDURE DIVISION内で A OF B / A(I) OF B のOF修飾を出力しない。A / A(I) として参照する。
- HTMLエスケープ、数値実体、バックスラッシュ付き比較演算子（&lt; &gt; &#60; &#62; \< \>）を出力しない。
- ELSE IF は禁止。ELSE の内側に IF を置き、IFごとにEND-IFを明示する。

【RecordMap】
{record_map_text(pre.record_map)}

【Factory診断 / Business Diff / Signature】
{report}

【compile #{no} stderr】
{comp.stderr}

【compile #{no} stdout】
{comp.stdout}

【元EASYソース】
{easy}

{ibm_fixed_literal_safety_prompt()}
{business_flow_safety_prompt()}

【V27.26 追加Repair制約】
- COMP-3を含む集団項目へのMOVE SPACESは禁止。INITIALIZEまたは子項目単位の初期化へ修正する。
- SELECT ASSIGN句は引用符付きファイルパスを避け、DD名と対応できる ASSIGN TO <ファイル名> へ修正する。
- REDEFINES対象とREDEFINES項目のレベル番号を必ず一致させる。05 WKYYYYを01 WYYYYがREDEFINESする形は禁止。
- DISPLAY CONSOLEはDISPLAYへ修正する。SPECIAL-NAMES. / CONSOLE IS SYSOUT. は削除する。
- RecordMap上の全体エリア名、特にO1AREAを削除せず、REDEFINESで保持する。

【修正対象COBOL】
{cobol}
"""

def _pct(ok: int, ng: int) -> float:
    return 100.0 if ok + ng == 0 else round(ok * 100.0 / (ok + ng), 1)

def _cobol_program_id(cobol: str) -> str:
    m = re.search(r"\bPROGRAM-ID\s*\.\s*([A-Z0-9_-]+)\s*\.", cobol or "", re.I)
    return safe_pid(m.group(1)) if m else ""

def static_cobol_diagnostics(cobol: str, pid: str, pre: PreCheckResult) -> Tuple[bool, str]:
    lines: List[str] = ["Factory自己診断 V27"]
    ok = ng = 0
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    cu = (cobol or "").upper()
    add("OK" if _cobol_program_id(cobol) == pid else "NG", f"PROGRAM-ID expected={pid} actual={_cobol_program_id(cobol) or '未検出'}")
    for div in ["IDENTIFICATION DIVISION", "ENVIRONMENT DIVISION", "DATA DIVISION", "PROCEDURE DIVISION"]:
        add("OK" if div in cu else "NG", f"DIVISION存在 {div}")
    add("OK" if "END PROGRAM" in cu else "NG", "END PROGRAM存在")
    escape_leaks = detect_markdown_escape_leak(cobol or "")
    add("OK" if not escape_leaks else "NG", "HTML/Markdown/比較演算子エスケープ混入なし" + (" " + ";".join(escape_leaks) if escape_leaks else ""))
    add("NG" if re.search(r"\bIF\b[^.\n]*\bTHEN\b", cobol or "", re.I) else "OK", "IF THEN混入なし")
    for fname, info in sorted((pre.record_map or {}).items()):
        if int(info.get("lrecl") or 0) > 0:
            add("OK" if str(info.get("lrecl")) in cu else "NG", f"FD LRECL {fname}={info.get('lrecl')}")
    proc_lines = _procedure_body_line_count(cobol)
    add("OK" if proc_lines > 1 else "NG", f"PROCEDURE DIVISION実処理行数={proc_lines}")
    add("NG" if re.search(r"PROCEDURE\s+DIVISION\s*\.\s*(?:GOBACK|STOP\s+RUN|EXIT\s+PROGRAM)\s*\.\s*(?:END\s+PROGRAM|$)", cobol or "", re.I | re.S) else "OK", "GOBACK/STOP/EXITのみ雛形でない")
    data_names = _extract_data_names_cobol(cobol)
    proc_ids = _extract_procedure_identifiers_cobol(cobol)
    undefined = sorted([x for x in proc_ids if x not in data_names and x not in {pid}])[:20]
    add("OK" if not undefined else "NG", "WORKING-STORAGE/DATA未定義参照なし" + (" 未定義候補=" + ",".join(undefined) if undefined else ""))
    flow_risks = detect_business_flow_risks(cobol)
    add("OK" if not flow_risks else "NG", "V27.33業務フロー危険パターンなし" + (" 検出=" + ";".join(flow_risks) if flow_risks else ""))
    sym_ok, sym_rep = validate_cobol_symbol_collisions(cobol)
    add("OK" if sym_ok else "NG", "V27.40 COBOL識別子名前空間衝突なし" + (" NGあり" if not sym_ok else ""))
    lines.append("\n" + sym_rep.rstrip())
    score = _pct(ok, ng)
    lines.append(f"\nSUMMARY OK={ok} NG={ng} SCORE={score}%")
    return ng == 0, "\n".join(lines) + "\n"


def _extract_call_signatures_easy(easy: str) -> List[Tuple[str, List[str]]]:
    """EASY側CALL名とUSING引数を抽出する。行末SEQやコメントは除外する。"""
    clean_lines: List[str] = []
    for line in nl(easy).splitlines():
        x = strip_seq(line)
        if not x.strip() or x.strip().startswith(("*", "//", "#", "__")):
            continue
        x = re.split(r"\s+\*", x, maxsplit=1)[0]
        clean_lines.append(x.rstrip())
    text = "\n".join(clean_lines)
    results: List[Tuple[str, List[str]]] = []
    pattern = re.compile(r"\bCALL\s+([A-Z0-9_.$#-]+)(.*?)(?=\n\s*(?:CALL|READ|WRITE|PUT|MOVE|COMPUTE|IF|PERFORM|JOB|PROC|FILE|END)\b|\Z)", re.I | re.S)
    for m in pattern.finditer(text):
        name = norm(m.group(1))
        body = m.group(2) or ""
        args: List[str] = []
        um = re.search(r"\bUSING\b(.*)", body, re.I | re.S)
        if um:
            arg_text = re.sub(r"[(),]", " ", um.group(1))
            for a in tokenize(arg_text):
                na = norm(a)
                if na and na not in {"USING"} and not re.fullmatch(r"\d{6,8}", na):
                    args.append(na)
        if name:
            results.append((name, args))
    return results


def _extract_call_signatures_cobol(cobol: str) -> List[Tuple[str, List[str]]]:
    """ADDONLY V27.27: COBOL側CALL名とUSING引数を抽出する。

    BY CONTENT / BY REFERENCE / BY VALUE はCALL引数そのものではないため、
    Business Diffの個数判定から除外する。
    """
    text = nl(cobol)
    results: List[Tuple[str, List[str]]] = []
    pattern = re.compile(r"\bCALL\s+['\"]?([A-Z0-9_.$#-]+)['\"]?(.*?)(?=\n\s*(?:CALL|READ|WRITE|MOVE|COMPUTE|IF|PERFORM|END-|END\s+PROGRAM|GOBACK|STOP|EXIT|CLOSE|OPEN)\b|\Z)", re.I | re.S)
    call_using_ignore = {"USING", "BY", "CONTENT", "REFERENCE", "VALUE", "END", "PROGRAM"}
    for m in pattern.finditer(text):
        name = norm(m.group(1))
        body = m.group(2) or ""
        args: List[str] = []
        um = re.search(r"\bUSING\b(.*)", body, re.I | re.S)
        if um:
            arg_text = um.group(1)
            arg_text = re.sub(r"\bBY\s+(CONTENT|REFERENCE|VALUE)\b", " ", arg_text, flags=re.I)
            arg_text = re.sub(r"[(),.]", " ", arg_text)
            for a in tokenize(arg_text):
                na = norm(a)
                if na and na not in call_using_ignore:
                    args.append(na)
        if name:
            results.append((name, args))
    return results

def _extract_data_names_cobol(cobol: str) -> set:
    """COBOL DATA DIVISION上のデータ名、88条件名、FD/SELECT名を軽量抽出する。"""
    names = set()
    for line in nl(cobol).splitlines():
        m = re.match(r"\s*(?:0?1|0?5|10|15|20|25|30|35|40|45|49|66|77|88)\s+([A-Z0-9_-]+)\b", line, re.I)
        if m:
            nm = norm(m.group(1))
            if nm and nm not in RESERVED and nm != "FILLER":
                names.add(nm)
        mfd = re.match(r"\s*FD\s+([A-Z0-9_-]+)\b", line, re.I)
        if mfd:
            names.add(norm(mfd.group(1)))
        msel = re.match(r"\s*SELECT\s+([A-Z0-9_-]+)\b", line, re.I)
        if msel:
            names.add(norm(msel.group(1)))
    return names


def _extract_procedure_identifiers_cobol(cobol: str) -> set:
    """ADDONLY V27.27: PROCEDURE DIVISIONで参照される識別子を軽量抽出する。

    改善点:
    - 000-MAIN-LOGIC SECTION. のような数字始まり＋ハイフン付きラベルを丸ごと除外する。
    - PERFORM先ラベルを除外する。
    - BY/CONTENT/REFERENCE/VALUEはCALL USING制御語として除外する。
    """
    text = nl(cobol)
    m = re.search(r"\bPROCEDURE\s+DIVISION\s*\.(.*?)(?:\bEND\s+PROGRAM\b|\Z)", text, re.I | re.S)
    if not m:
        return set()
    proc_text = m.group(1)
    paragraph_names = set()
    for line in nl(proc_text).splitlines():
        st = line.strip().rstrip('.')
        pm = re.match(r"^([A-Z0-9][A-Z0-9_-]*)\s+(?:SECTION|PARA|PARAGRAPH)$", st, re.I)
        if pm:
            label = norm(pm.group(1))
            paragraph_names.add(label)
            # 数字接頭辞を落とした形も誤検知防止用に除外する。
            paragraph_names.add(re.sub(r"^[0-9]+-", "", label))
        elif re.match(r"^[0-9A-Z][A-Z0-9_-]*$", st, re.I):
            label = norm(st)
            paragraph_names.add(label)
            paragraph_names.add(re.sub(r"^[0-9]+-", "", label))
    # PERFORM先ラベルも参照識別子ではないため除外する。
    for pm in re.finditer(r"\bPERFORM\s+([0-9A-Z][A-Z0-9_-]*)\b", proc_text, re.I):
        label = norm(pm.group(1))
        paragraph_names.add(label)
        paragraph_names.add(re.sub(r"^[0-9]+-", "", label))
    proc = re.sub(r"'[^']*'|\"[^\"]*\"", " ", proc_text)
    toks = [norm(t) for t in re.findall(r"\b[0-9A-Z][A-Z0-9_-]*\b", proc, re.I)]
    ignore = set(RESERVED) | paragraph_names | {
        "GOBACK", "STOP", "RUN", "TRUE", "FALSE", "SECTION", "PARAGRAPH", "PARA",
        "OPEN", "CLOSE", "INPUT", "OUTPUT", "AT", "END", "NOT", "SET", "INITIALIZE",
        "LESS", "GREATER", "THAN", "EQUAL", "LOW", "HIGH", "VALUES",
        "END-READ", "END-PERFORM", "END-IF", "END-WRITE", "NOT-AT",
        "IS", "ARE", "TO", "FROM", "BY", "CONTENT", "REFERENCE", "VALUE",
        "UNTIL", "VARYING", "AFTER", "BEFORE", "RECORD",
        "I", "J", "K"
    }
    return {t for t in toks if t and t not in ignore and not t.isdigit()}

def _procedure_body_line_count(cobol: str) -> int:
    m = re.search(r"\bPROCEDURE\s+DIVISION\s*\.(.*?)(?:\bEND\s+PROGRAM\b|\Z)", nl(cobol), re.I | re.S)
    if not m:
        return 0
    lines = []
    for line in nl(m.group(1)).splitlines():
        st = line.strip()
        if st and not st.startswith("*"):
            lines.append(st)
    return len(lines)


def _recordmap_children_by_parent(pre: PreCheckResult) -> Dict[str, List[str]]:
    mp: Dict[str, List[str]] = {}
    for _, info in sorted((pre.record_map or {}).items()):
        for f in info.get("fields", []):
            parent = norm(f.get("parent"))
            field = norm(f.get("field"))
            if parent and field:
                mp.setdefault(parent, []).append(field)
    return mp

def _recordmap_occurs_parents(pre: PreCheckResult) -> set:
    out = set()
    for _, info in sorted((pre.record_map or {}).items()):
        for f in info.get("fields", []):
            if int(f.get("occurs") or 1) > 1:
                nm = norm(f.get("field"))
                if nm:
                    out.add(nm)
    return out

def _extract_easy_assignments(easy: str) -> List[Tuple[str, str, str]]:
    """ADDONLY V27.37: EASY代入文を dst, src, subscript の単位で抽出する。"""
    out: List[Tuple[str, str, str]] = []
    for line in nl(easy).splitlines():
        x = remove_comment(line)
        if not x or "=" not in x:
            continue
        if re.match(r"^(IF|WHEN|PERFORM|COMPUTE)\b", x, re.I):
            continue
        m = re.match(r"^\s*([A-Z0-9_-]+)\s*=\s*([A-Z0-9_-]+)\s*(?:\(\s*([A-Z0-9_-]+)\s*\))?", x, re.I)
        if m:
            out.append((norm(m.group(1)), norm(m.group(2)), norm(m.group(3) or "")))
    return out

def assignment_grain_diff(easy: str, cobol: str, pre: PreCheckResult) -> Tuple[bool, str, int, int]:
    """ADDONLY V27.37: EASY原文の代入粒度とCOBOL MOVE粒度の一致を汎用検証する。"""
    lines = ["ASSIGNMENT GRAIN DIFF V27.39"]
    ok = ng = 0
    children = _recordmap_children_by_parent(pre)
    occurs_parents = _recordmap_occurs_parents(pre)
    cu = nl(cobol or "").upper()
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    for dst, src, idx in _extract_easy_assignments(easy):
        src_is_group = src in children or src in occurs_parents
        dst_is_group = dst in children
        if idx and src_is_group and dst_is_group:
            # 親GROUP代入: MOVE SRC(I) TO DST が保持されていること。
            expected = re.search(r"\bMOVE\s+" + re.escape(src) + r"\s*\(\s*" + re.escape(idx) + r"\s*\)\s+TO\s+" + re.escape(dst) + r"\b", cu)
            src_children = set(children.get(src, []))
            dst_children = set(children.get(dst, []))
            child_move_found = False
            for sc in src_children:
                if re.search(r"\bMOVE\s+" + re.escape(sc) + r"\s*\(\s*" + re.escape(idx) + r"\s*\)\s+TO\s+", cu):
                    child_move_found = True
                    break
            add("OK" if expected else "NG", f"親GROUP代入粒度保持 {dst} = {src}({idx})")
            if child_move_found and not expected:
                add("NG", f"親GROUP代入が子項目MOVEへ分解されています src={src} dst={dst}")
            # V27.38: GROUP MOVEを保持する場合は、受信先GROUP定義の全子項目も保持する。
            if expected and dst in children:
                child_specs = _recordmap_child_specs_by_parent(pre).get(dst, [])
                for df in child_specs:
                    dc = norm(df.get("field"))
                    if dc:
                        add("OK" if re.search(r"\b" + re.escape(dc) + r"\b", cu) else "NG", f"GROUP定義完全再現 dst={dst} child={dc}")
        elif idx:
            # 子項目代入などは、該当MOVEがあることだけ軽く見る。
            expected = re.search(r"\bMOVE\s+" + re.escape(src) + r"\s*\(\s*" + re.escape(idx) + r"\s*\)\s+TO\s+" + re.escape(dst) + r"\b", cu)
            add("OK" if expected or src not in occurs_parents else "NG", f"添字付き代入保持 {dst} = {src}({idx})")
    lines.append(f"SUMMARY OK={ok} NG={ng} SCORE={_pct(ok, ng)}%")
    return ng == 0, "\n".join(lines) + "\n", ok, ng

def business_logic_diff(easy: str, cobol: str, pid: str, pre: PreCheckResult) -> Tuple[bool, str, int, int, float]:
    lines = ["業務ロジック差分検証 V27-ws-procedure-callusing"]
    ok = ng = 0
    cu = (cobol or "").upper()
    easy_calls = _extract_call_signatures_easy(easy)
    cobol_calls = _extract_call_signatures_cobol(cobol)
    def add(stat: str, msg: str) -> None:
        nonlocal ok, ng
        if stat == "OK": ok += 1
        else: ng += 1
        lines.append(f"[{stat}] {msg}")
    add("OK" if _cobol_program_id(cobol) == pid else "NG", f"PROGRAM-ID expected={pid} actual={_cobol_program_id(cobol)}")
    for fname, info in sorted((pre.record_map or {}).items()):
        add("OK" if str(info.get("lrecl")) in cu else "NG", f"LRECL {fname}={info.get('lrecl')}")
        for f in info.get("fields", []):
            name = norm(f.get("field"))
            if name:
                add("OK" if re.search(r"\b" + re.escape(name) + r"\b", cu) else "NG", f"FIELD保持 {name}")
    for op in ["CALL", "READ", "WRITE", "PUT", "MOVE", "IF", "COMPUTE", "PERFORM"]:
        if re.search(r"\b" + op + r"\b", nl(easy), re.I):
            add("OK" if op in cu else "NG", f"命令保持 {op}")
    add("OK" if len(cobol_calls) >= len(easy_calls) else "NG", f"CALL件数保持 EASY={len(easy_calls)} COBOL={len(cobol_calls)}")
    for idx, (call_name, easy_args) in enumerate(easy_calls, 1):
        matched = [c for c in cobol_calls if c[0] == call_name]
        add("OK" if matched else "NG", f"CALL名保持 #{idx} {call_name}")
        if matched:
            cobol_args = matched[0][1]
            add("OK" if len(cobol_args) >= len(easy_args) else "NG", f"CALL USING個数保持 {call_name} EASY={len(easy_args)} COBOL={len(cobol_args)}")
            for pos, arg in enumerate(easy_args, 1):
                exists = pos <= len(cobol_args) and cobol_args[pos - 1] == arg
                loose = arg in cobol_args
                add("OK" if exists or loose else "NG", f"CALL USING引数保持 {call_name} #{pos} {arg}")
    proc_lines = _procedure_body_line_count(cobol)
    add("OK" if proc_lines > 1 else "NG", f"PROCEDURE DIVISION実処理行数={proc_lines}")
    add("NG" if re.search(r"PROCEDURE\s+DIVISION\s*\.\s*(?:GOBACK|STOP\s+RUN|EXIT\s+PROGRAM)\s*\.\s*(?:END\s+PROGRAM|$)", cobol or "", re.I | re.S) else "OK", "GOBACK/STOP/EXITのみ雛形でない")
    data_names = _extract_data_names_cobol(cobol)
    proc_ids = _extract_procedure_identifiers_cobol(cobol)
    undefined = sorted([x for x in proc_ids if x not in data_names and x not in {pid}])[:20]
    add("OK" if not undefined else "NG", "WORKING-STORAGE/DATA未定義参照なし" + (" 未定義候補=" + ",".join(undefined) if undefined else ""))
    flow_risks = detect_business_flow_risks(cobol)
    add("OK" if not flow_risks else "NG", "V27.33業務フロー危険パターンなし" + (" 検出=" + ";".join(flow_risks) if flow_risks else ""))
    grain_ok, grain_rep, grain_ok_count, grain_ng_count = assignment_grain_diff(easy, cobol, pre)
    add("OK" if grain_ok else "NG", "V27.37 EASY代入粒度保持" + (" NGあり" if not grain_ok else ""))
    lines.append("\n" + grain_rep.rstrip())
    ok += grain_ok_count
    ng += grain_ng_count
    score = _pct(ok, ng)
    lines.insert(1, f"SUMMARY OK={ok} NG={ng} SCORE={score}%")
    return ng == 0, "\n".join(lines) + "\n", ok, ng, score

def business_signature_diff(easy: str, cobol: str, pre: PreCheckResult) -> Tuple[bool, str, float]:
    ok = "PROCEDURE DIVISION" in (cobol or "").upper()
    score = 100.0 if ok else 0.0
    return ok, f"Business Signature Engine V27-light\nSUMMARY OK={1 if ok else 0} NG={0 if ok else 1} SCORE={score}%\n", score

def compile_cobol(cobol: str, pid: str) -> CompileResult:
    """V27.45: Windows/GnuCOBOL環境を安定化してcobcを実行する。"""
    extra_bins = [
        r"C:\ProgramData\chocolatey\lib\gnucobol\tools\bin",
        r"C:\ProgramData\chocolatey\bin",
    ]
    env = os.environ.copy()
    current_path = env.get("PATH", "")
    env["PATH"] = os.pathsep.join(extra_bins + [current_path])

    preferred_cobc = Path(extra_bins[0]) / "cobc.exe"
    cobc = str(preferred_cobc) if preferred_cobc.exists() else (shutil.which("cobc", path=env["PATH"]) or "")
    gcc = shutil.which("gcc", path=env["PATH"])

    if not gcc:
        return CompileResult(
            False,
            127,
            "",
            "gcc.exe がPATH上に見つかりません。C:\\ProgramData\\chocolatey\\lib\\gnucobol\\tools\\bin をPATHへ追加してください。",
            "gcc --version",
        )
    if not cobc:
        return CompileResult(False, 127, "", "cobc(GnuCOBOL) がPATH上に見つかりません。", "cobc -x -free")

    with tempfile.TemporaryDirectory() as td:
        cbl = Path(td) / f"{safe_pid(pid).lower()}.cbl"
        exe = Path(td) / safe_pid(pid).lower()
        cbl.write_text(cobol, encoding="utf-8", newline="\n")
        cmd = [cobc, "-x", "-free", "-o", str(exe), str(cbl)]
        try:
            p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120, env=env)
        except Exception as e:
            return CompileResult(False, 126, "", f"cobc実行例外: {repr(e)}", " ".join(cmd))
        return CompileResult(p.returncode == 0, p.returncode, p.stdout or "", p.stderr or "", " ".join(cmd))


def is_environment_compile_error(comp: CompileResult) -> bool:
    """ADDONLY V27.27: GnuCOBOL/GCC/MinGW環境側の失敗を検出する。"""
    msg = ((comp.stderr or "") + "\n" + (comp.stdout or "")).lower()
    env_markers = [
        "cobc(gnucobol) がpath上に見つかりません",
        "'gcc'", "gcc is not recognized", "no such file or directory: gcc",
        "gcc' は", "内部コマンドまたは外部コマンド", "操作可能なプログラム", "認識されていません",
        "corecrt.h", "crtdefs.h", "stddef.h", "x86_64-w64-mingw32",
        "expected ';' before 'typedef'", "mingw", "chocolatey\\lib\\gnucobol",
        "cob125", "temporary directory", "cannot execute", "linker", "ld.exe"
    ]
    return any(x in msg for x in env_markers)

def compile_error_summary(comp: Optional[CompileResult], max_lines: int = 10, max_chars: int = 1200) -> str:
    """ADDONLY V27.20: 全文ではなく、手修正に必要なコンパイル要約だけを返す。"""
    if not comp:
        return "compile resultなし"
    raw = nl((comp.stderr or "") + "\n" + (comp.stdout or "")).strip()
    if not raw:
        return f"returncode={comp.returncode} stderr/stdoutなし"
    picked: List[str] = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        low = s.lower()
        if ("error" in low or "syntax" in low or "undefined" in low or "not defined" in low
                or "invalid" in low or "warning" in low or "unknown" in low or ":" in s):
            picked.append(s)
        if len(picked) >= max_lines:
            break
    if not picked:
        picked = [x.strip() for x in raw.splitlines() if x.strip()][:max_lines]
    out = " / ".join(picked)
    if len(out) > max_chars:
        out = out[:max_chars] + "..."
    return out or f"returncode={comp.returncode}"

def cobol_fix_instruction_text(cobol: str, comp: Optional[CompileResult] = None) -> str:
    """V27.48: 画面/ZIP向け手修正指示を最小化。業務ロジック保持の要点だけを出す。"""
    lines: List[str] = []
    lines.append("COBOL手修正指示 V27.49")
    lines.append("")
    lines.append("目的:")
    lines.append("- 業務ロジックは変更しない。")
    lines.append("- EASY由来の READ / WRITE / PUT / CALL / IF / MOVE / COMPUTE / PERFORM は削除しない。")
    lines.append("- 修正対象はコンパイル阻害要因だけに限定する。")
    lines.append("")
    lines.append("コンパイル要約:")
    lines.append("- " + compile_error_summary(comp))
    lines.append("")
    lines.append("確認ポイント:")
    lines.append("1. CALL USINGの引数名・引数数・順序・リテラルをEASY原文どおり保持する。")
    lines.append("2. PROCEDURE DIVISION参照名はDATA DIVISIONまたはWORKING-STORAGE SECTIONに定義する。")
    lines.append("3. 001/005/010等の3桁レベル番号、IF THEN、END-WRITE、HTML/Markdownエスケープを残さない。")
    lines.append("4. GROUP MOVEはEASY原文の代入粒度を保持し、長さ不一致時のみ子項目MOVEへ展開する。")
    lines.append("5. コンパイル成功だけを目的にGOBACKだけの雛形へ戻さない。")
    return "\n".join(lines).rstrip() + "\n"

def recompile_cobol_source(cobol: str, file_name: str, progress: Optional[Callable[[str, str, str], None]] = None) -> ConversionResult:
    """ADDONLY V27.20: 修正済みCOBOLをアップロードしてCompileだけ実行する。Geminiは呼ばない。"""
    def log(a: str, b: str, c: str) -> None:
        if progress:
            progress(a, b, c)
    pid = _cobol_program_id(cobol) or safe_pid(file_name or "MIGRATED")
    res = ConversionResult(cobol_source=finalize_cobol_v2751(static_cobol_cleanup(cobol)), model_used_stage1="manual-cobol", model_used_stage2="manual-cobol")
    log("COBOLUpload", "OK", f"PROGRAM-ID={pid}")
    log("Compile", "RUN", "アップロードCOBOLをcobc -x -freeで再コンパイル")
    comp = compile_cobol(res.cobol_source, pid)
    res.compile_result = comp
    res.compile_stdout = comp.stdout
    res.compile_stderr = comp.stderr
    res.compile_ok = comp.ok
    res.ok = comp.ok
    res.messages.append(compile_error_summary(comp))
    log("Compile", "OK" if comp.ok else "NG", "再コンパイル成功" if comp.ok else "要約=" + compile_error_summary(comp))
    return res

# ============================================================
# V27.43: ローカルCOBOL生成デッドコードは削除。429時もローカル生成へフォールバックしない。

def is_probably_python_source(text: str, file_name: str = "") -> bool:
    name = (file_name or "").lower()
    if name.endswith(".py"):
        return True
    head = "\n".join(nl(text).splitlines()[:80])
    markers = ["from __future__ import", "import os", "import re", "def ", "class ", "@dataclass", "if __name__ ==", "streamlit", "subprocess."]
    return sum(1 for m in markers if m in head) >= 2

def is_probably_easy_source(text: str) -> bool:
    t = nl(text)
    if not t.strip():
        return False
    if re.search(r"^\s*(FILE|%FILE)\s+[A-Z0-9_-]+", t, re.I | re.M):
        return True
    if re.search(r"^\s*(JOB|PROC|START|FINISH)\b", t, re.I | re.M):
        return True
    if re.search(r"^\s*[A-Z][A-Z0-9_-]+\s+\d+\s+\d+\s+[A-Z]\b", t, re.I | re.M):
        return True
    return False

def run_conversion(easy: str, file_name: str, lrecl_in: str, do_compile: bool, progress: Optional[Callable[[str, str, str], None]] = None, api_key_override: str = "") -> ConversionResult:
    global RUNTIME_GEMINI_API_KEY_OVERRIDE
    RUNTIME_GEMINI_API_KEY_OVERRIDE = (api_key_override or "").strip()
    def log(a: str, b: str, c: str) -> None:
        if progress:
            progress(a, b, c)
    pid = program_id(easy, file_name)
    if is_probably_python_source(easy, file_name):
        msg = "入力ファイルはPythonソースです。EASYソースではないため変換を停止しました。"
        log("Input", "NG", msg)
        return ConversionResult(False, False, messages=[msg])
    if not is_probably_easy_source(easy):
        msg = "EASYソースとして判定できません。FILE/JOB/PROC/項目定義を確認してください。"
        log("Input", "NG", msg)
        return ConversionResult(False, False, messages=[msg])
    pre = run_precheck(easy, lrecl_in)
    log("RecordMap", "OK" if pre.ok else "NG", f"FILE数={len(pre.record_map)}")
    if not pre.ok:
        return ConversionResult(False, False, messages=pre.errors, precheck=pre)
    res = ConversionResult(precheck=pre)
    log("Gemini", "KEY", "source=" + gemini_api_key_source_from_runtime() + " APIキー=" + gemini_api_key_mask())
    log("Cache", "OFF", "")

    # ADDONLY V27.20: Stage1は必ずGemini 2.5 Flashで実行する。キャッシュ/ローカル解析は禁止。
    p1 = stage1_prompt(easy, pid, pre)
    res.prompt_stage1 = p1
    res.cache_key_stage1 = ""
    recordmap_txt = record_map_text(pre.record_map)
    stage1_payload_bytes = gemini_payload_bytes(p1, "stage1")
    log("Stage1", "INPUT_CHARS", stage_trace_line(EASY=text_chars(easy), RecordMap=text_chars(recordmap_txt), Prompt=text_chars(p1)))
    log("Stage1", "PAYLOAD_BYTES", str(stage1_payload_bytes))
    try:
        log("Stage1", "RUN", "Gemini構造解析開始")
        txt1, model1, msgs1 = call_gemini(p1, "stage1", ["gemini-2.5-flash"], retry_logger=lambda m: log("Stage1", "RETRY", m))
        res.stage1_text = txt1
        res.model_used_stage1 = model1
        res.messages.extend(msgs1)
        log("Stage1", "OUTPUT_CHARS", str(text_chars(txt1)))
        log("Stage1", "OK", f"model={model1}")
    except GeminiRateLimitError as e:
        res.api_limited = True
        res.api_limited_message = str(e)
        res.messages.append(str(e))
        log("Stage1", "429", "Gemini API制限: " + gemini_429_reason(e))
        return res
    except GeminiTransientError as e:
        res.messages.append(str(e))
        log("Stage1", "一時混雑", "Gemini一時混雑 / " + stage_payload_503_hint(stage1_payload_bytes))
        return res
    except Exception as e:
        res.messages.append(str(e))
        log("Stage1", "NG", "Gemini構造解析失敗")
        return res

    p2 = stage2_prompt(easy, pid, pre, res.stage1_text)
    res.prompt_stage2 = p2
    res.cache_key_stage2 = ""
    stage2_payload_bytes = gemini_payload_bytes(p2, "stage2")
    log("Stage2", "INPUT_CHARS", stage_trace_line(EASY=text_chars(easy), RecordMap=text_chars(recordmap_txt), Stage1=text_chars(res.stage1_text), Prompt=text_chars(p2)))
    log("Stage2", "PAYLOAD_BYTES", str(stage2_payload_bytes))
    try:
        log("Stage2", "RUN", "COBOL生成開始")
        txt2, model2, msgs2 = call_gemini(p2, "stage2", ["gemini-2.5-flash"], retry_logger=lambda m: log("Stage2", "RETRY", m))
        res.model_used_stage2 = model2
        res.messages.extend(msgs2)
        cobol = txt2
        log("Stage2", "OUTPUT_CHARS", str(text_chars(txt2)))
        log("Stage2", "OK", f"model={model2}")
    except GeminiRateLimitError as e:
        # ADDONLY V27.20: 429時のローカルCOBOL生成は禁止。Gemini成功時だけCOBOLを生成する。
        res.api_limited = True
        res.api_limited_message = str(e)
        res.messages.append(str(e))
        log("Stage2", "429", "Gemini API制限: " + gemini_429_reason(e) + " ローカル生成は行いません。")
        return res
    except GeminiTransientError as e:
        res.messages.append(str(e))
        log("Stage2", "一時混雑", "Gemini一時混雑 / " + stage_payload_503_hint(stage2_payload_bytes))
        return res
    except Exception as e:
        res.messages.append(str(e))
        log("Stage2", "NG", "Gemini COBOL生成失敗")
        return res

    cobol = finalize_cobol_v2751(sync_end(static_compile_repair(cobol, pre, easy), pid))
    res.cobol_source = cobol
    res.diagnostic_ok, res.diagnostic_report = static_cobol_diagnostics(cobol, pid, pre)
    res.business_ok, res.business_report, res.business_ok_count, res.business_ng_count, res.business_score = business_logic_diff(easy, cobol, pid, pre)
    res.signature_ok, res.signature_report, res.signature_score = business_signature_diff(easy, cobol, pre)
    fd_ok, fd_report = static_fd_validation_report(cobol, pre)
    res.diagnostic_ok = res.diagnostic_ok and fd_ok
    res.diagnostic_report = (res.diagnostic_report or "") + "\n" + fd_report
    log("FD-CHECK", "OK" if fd_ok else "NG", "RecordMap→FD/REDEFINES/OCCURS/OPEN-CLOSE検証")
    fixed_ok, fixed_report = validate_ibm_fixed_from_free(cobol)
    res.diagnostic_ok = res.diagnostic_ok and fixed_ok
    res.diagnostic_report = (res.diagnostic_report or "") + "\n" + fixed_report
    log("IBM-FIXED-CHECK", "OK" if fixed_ok else "NG", "固定形式72桁/継続行検証")
    final_ok, final_report = validate_final_output_gate_v2743(cobol)
    res.diagnostic_ok = res.diagnostic_ok and final_ok
    res.diagnostic_report = (res.diagnostic_report or "") + "\n" + final_report
    log("FINAL-GATE", "OK" if final_ok else "NG", "V27.44 最終出力ゲート")
    if not final_ok:
        res.ok = False
        res.compile_ok = False
        res.messages.append("V27.44: 最終出力ゲートでNGを検出したため停止しました。")
        return res

    if not do_compile:
        res.ok = True
        res.compile_ok = None
        log("Compile", "SKIP", "コンパイル未実行")
        return res

    # ADDONLY V27.40: Compile前に識別子重複が残っていればNG診断として停止する。
    sym_ok_pre, sym_report_pre = validate_cobol_symbol_collisions(cobol)
    res.diagnostic_ok = res.diagnostic_ok and sym_ok_pre
    res.diagnostic_report = (res.diagnostic_report or "") + "\n" + sym_report_pre
    log("SYMBOL-CHECK", "OK" if sym_ok_pre else "NG", "Compile前 COBOL全識別子名前空間衝突検査")
    if not sym_ok_pre:
        res.ok = False
        res.compile_ok = False
        res.messages.append("V27.40: Compile前にCOBOL識別子重複を検出したため、コンパイルを停止しました。")
        return res

    log("Compile #1", "RUN", "cobc -x -free")
    comp1 = compile_cobol(cobol, pid)
    res.compile_result = comp1
    res.compile_stdout = comp1.stdout
    res.compile_stderr = comp1.stderr
    if comp1.ok:
        res.ok = True
        res.compile_ok = True
        log("Compile #1", "OK", "初回コンパイル成功")
        return res
    if is_environment_compile_error(comp1):
        res.ok = True
        res.compile_ok = False
        res.messages.append("コンパイル環境エラーのためGemini修復は実行しません。")
        log("Compile #1", "ENV", "コンパイル環境エラー")
        return res

    report = res.diagnostic_report + "\n" + res.business_report + "\n" + res.signature_report
    rp = repair_prompt(easy, cobol, comp1, pre, pid, 1, report)
    res.prompt_repair = rp
    repair_payload_bytes = gemini_payload_bytes(rp, "repair")
    log("Repair", "INPUT_CHARS", stage_trace_line(EASY=text_chars(easy), COBOL=text_chars(cobol), Report=text_chars(report), Prompt=text_chars(rp)))
    log("Repair", "PAYLOAD_BYTES", str(repair_payload_bytes))
    try:
        # ADDONLY V27.10: Compile NG後のGemini Repairは60秒後に1回だけ実行する。
        if COMPILE_RETRY_WAIT_SECONDS > 0:
            log("CompileRetry", "WAIT", f"Compile NG。{COMPILE_RETRY_WAIT_SECONDS}秒後にGemini Repairを1回だけ実行")
            time.sleep(COMPILE_RETRY_WAIT_SECONDS)
        log("Repair", "RUN", "Gemini Repair開始")
        repaired, modelr, msgsr = call_gemini(rp, "repair", ["gemini-2.5-flash"], retry_logger=lambda m: log("Repair", "RETRY", m))
        res.model_used_repair = modelr
        res.messages.extend(msgsr)
        log("Repair", "OUTPUT_CHARS", str(text_chars(repaired)))
        cobol2 = finalize_cobol_v2740(sync_end(static_compile_repair(repaired, pre, easy), pid))
        res.cobol_source = cobol2
        # ADDONLY V27.40: Repair後もCompile前に識別子重複が残っていればNG診断として停止する。
        sym_ok_pre2, sym_report_pre2 = validate_cobol_symbol_collisions(cobol2)
        res.diagnostic_report = (res.diagnostic_report or "") + "\n" + sym_report_pre2
        log("SYMBOL-CHECK", "OK" if sym_ok_pre2 else "NG", "Repair後Compile前 COBOL全識別子名前空間衝突検査")
        if not sym_ok_pre2:
            res.compile_ok = False
            res.ok = False
            res.messages.append("V27.40: Repair後もCOBOL識別子重複を検出したため、Compile #2を停止しました。")
            return res
        log("Compile #2", "RUN", "修復後コンパイル")
        comp2 = compile_cobol(cobol2, pid)
        res.repair_compile_result = comp2
        res.compile_stdout = comp2.stdout
        res.compile_stderr = comp2.stderr
        res.compile_ok = comp2.ok
        res.ok = comp2.ok
        if (not comp2.ok) and is_environment_compile_error(comp2):
            res.ok = True
            res.compile_ok = False
            res.messages.append("V27.41: Compile #2はgcc/GnuCOBOL環境エラーのため、COBOLソース修復ではなく環境確認が必要です。")
            log("Compile #2", "ENV", "コンパイル環境エラー")
        res.diagnostic_ok, res.diagnostic_report = static_cobol_diagnostics(cobol2, pid, pre)
        res.business_ok, res.business_report, res.business_ok_count, res.business_ng_count, res.business_score = business_logic_diff(easy, cobol2, pid, pre)
        res.signature_ok, res.signature_report, res.signature_score = business_signature_diff(easy, cobol2, pre)
        fd_ok2, fd_report2 = static_fd_validation_report(cobol2, pre)
        res.diagnostic_ok = res.diagnostic_ok and fd_ok2
        res.diagnostic_report = (res.diagnostic_report or "") + "\n" + fd_report2
        log("FD-CHECK", "OK" if fd_ok2 else "NG", "修復後RecordMap→FD/REDEFINES/OCCURS/OPEN-CLOSE検証")
        fixed_ok2, fixed_report2 = validate_ibm_fixed_from_free(cobol2)
        res.diagnostic_ok = res.diagnostic_ok and fixed_ok2
        res.diagnostic_report = (res.diagnostic_report or "") + "\n" + fixed_report2
        log("IBM-FIXED-CHECK", "OK" if fixed_ok2 else "NG", "修復後固定形式72桁/継続行検証")
        final_ok2, final_report2 = validate_final_output_gate_v2743(cobol2)
        res.diagnostic_ok = res.diagnostic_ok and final_ok2
        res.diagnostic_report = (res.diagnostic_report or "") + "\n" + final_report2
        log("FINAL-GATE", "OK" if final_ok2 else "NG", "修復後V27.44 最終出力ゲート")
        if not final_ok2:
            res.ok = False
            res.compile_ok = False
            res.messages.append("V27.44: 修復後の最終出力ゲートでNGを検出しました。")
            return res
        if not is_environment_compile_error(comp2):
            log("Compile #2", "OK" if comp2.ok else "NG", "最大2回で終了")
        return res
    except GeminiRateLimitError as e:
        res.api_limited = True
        res.api_limited_message = str(e)
        res.messages.append(str(e))
        log("Repair", "429", "Gemini API制限: " + gemini_429_reason(e) + " Compile Repair未完了。")
        return res
    except GeminiTransientError as e:
        res.messages.append(str(e))
        log("Repair", "一時混雑", "Gemini一時混雑 / " + stage_payload_503_hint(repair_payload_bytes))
        return res
    except Exception as e:
        res.messages.append(str(e))
        log("Repair", "NG", "Gemini Repair失敗")
        return res

def fix_text(res: ConversionResult) -> str:
    """ADDONLY V27.20: 手修正指示を明確化。"""
    compile_status = "OK" if res.compile_ok is True else ("SKIP" if res.compile_ok is None else "NG")
    comp = res.repair_compile_result or res.compile_result
    return (
        "手修正対応指示\n\n"
        + f"COMPILE_STATUS={compile_status}\n"
        + "COMPILE_SUMMARY=" + compile_error_summary(comp) + "\n\n"
        + cobol_fix_instruction_text(res.cobol_source or "", comp)
        + "\nFactory自己診断\n" + (res.diagnostic_report or "")
        + "\nBusiness Diff\n" + (res.business_report or "")
        + "\nBusiness Signature\n" + (res.signature_report or "")
        + "\nRecordMap\n" + (record_map_text(res.precheck.record_map) if res.precheck else "")
    )

def zip_bytes(res: ConversionResult, pid: str) -> bytes:
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    tmp.close()
    list_text = (
        "AISIN EASY to COBOL Migration Factory LIST\n"
        f"PROGRAM-ID: {pid}\n"
        f"APP_VERSION: {APP_VERSION}\n"
        f"MODEL: {DEFAULT_MODEL}\n\n"
        "===== COMPILE RESULT =====\n"
        + ("OK\n" if res.compile_ok is True else ("ENV/SKIP\n" if (res.compile_result and is_environment_compile_error(res.compile_result)) else "NG/SKIP\n"))
        + "\n===== COMPILE SUMMARY =====\n"
        + (compile_error_summary(res.repair_compile_result or res.compile_result) + "\n")
        + "エラーログ全文は出力抑止しています。\n"
        + "\n===== RECORD MAP =====\n"
        + (record_map_text(res.precheck.record_map) if res.precheck else "")
        + "\n\n===== FACTORY DIAGNOSTIC =====\n"
        + (res.diagnostic_report or "")
        + "\n===== BUSINESS DIFF =====\n"
        + (res.business_report or "")
        + "\n===== BUSINESS SIGNATURE =====\n"
        + (res.signature_report or "")
    )
    with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{pid.lower()}_converted.txt", res.cobol_source or "")
        z.writestr(f"{pid.lower()}_list.txt", list_text)
        z.writestr(f"{pid.lower()}_recordmap.txt", record_map_text(res.precheck.record_map) if res.precheck else "")
        z.writestr(f"{pid.lower()}_manual_fix.txt", fix_text(res))
    data = Path(tmp.name).read_bytes()
    Path(tmp.name).unlink(missing_ok=True)
    return data

def streamlit_main() -> None:
    import streamlit as st
    st.set_page_config(page_title=APP_TITLE, layout="wide", initial_sidebar_state="collapsed")
    st.title(APP_TITLE)
    st.session_state.setdefault("result", None)
    st.session_state.setdefault("pid", "MIGRATED")
    st.session_state.setdefault("history", [])

    left, right = st.columns([1, 1])
    with left:
        st.subheader("入力")
        uploaded = st.file_uploader("EASYソース", type=None)
        easy_text = decode_bytes(uploaded.getvalue()) if uploaded else ""
        file_name = uploaded.name if uploaded else "MIGRATED.easy"
        lrecl_in = st.text_input("I/O LRECL", value=DEFAULT_LRECL_TEXT, placeholder="例: INA=64,INB=72,OUT1=92")
        api_key_ui = st.text_input("Gemini APIキー（ここに入れた値を最優先）", value="", type="password")
        do_compile = st.checkbox("cobc -x -free コンパイルを実行", value=True)
        run = st.button("COBOLMigration実行", type="primary", disabled=(not bool(uploaded)))
        st.divider()
        st.subheader("COBOL再コンパイル")
        uploaded_cobol = st.file_uploader("修正済みCOBOLソース", type=["cbl", "cob", "txt"], key="recompile_cobol")
        cobol_text = decode_bytes(uploaded_cobol.getvalue()) if uploaded_cobol else ""
        cobol_file_name = uploaded_cobol.name if uploaded_cobol else "MIGRATED.cbl"
        recompile = st.button("COBOL再コンパイル", disabled=(not bool(uploaded_cobol)))

    with right:
        st.subheader("処理結果")
        log_box = st.empty()
        # ADDONLY V27.41: ダウンロードボタン押下などのStreamlit rerunでも処理履歴を消さず再描画する。
        if st.session_state.get("history"):
            log_box.text("\n".join(st.session_state.history[-20:]))
        if run:
            hist: List[str] = []
            start_time = time.time()
            start_clock = time.strftime("%H:%M:%S")
            hist.append(f"{0.0:7.1f}秒 | {start_clock} | 開始 | OK | COBOLMigration開始")
            log_box.text("\n".join(hist[-100:]))

            def progress(stage: str, status: str, msg: str) -> None:
                elapsed = time.time() - start_time
                now = time.strftime("%H:%M:%S")
                hist.append(f"{elapsed:7.1f}秒 | {now} | {stage} | {status} | {msg}")
                log_box.text("\n".join(hist[-100:]))

            res = run_conversion(easy_text, file_name, lrecl_in, do_compile, progress, api_key_override=api_key_ui)
            if res.compile_ok is True:
                hist.append("変換成功 | コンパイル成功")
            elif res.ok:
                hist.append("変換成功 | コンパイル未実行または未確定")
            else:
                hist.append("変換未完了または要確認")
            log_box.text("\n".join(hist[-20:]))
            st.session_state.result = res
            st.session_state.pid = program_id(easy_text, file_name)
            st.session_state.history = hist

        if recompile:
            # ADDONLY V27.41: 再コンパイル時は既存履歴を消さず、後ろへ追記する。
            hist: List[str] = list(st.session_state.get("history", []))
            start_time = time.time()
            start_clock = time.strftime("%H:%M:%S")
            hist.append(f"{0.0:7.1f}秒 | {start_clock} | 開始 | OK | COBOL再コンパイル開始")
            log_box.text("\n".join(hist[-100:]))

            def progress_recompile(stage: str, status: str, msg: str) -> None:
                elapsed = time.time() - start_time
                now = time.strftime("%H:%M:%S")
                hist.append(f"{elapsed:7.1f}秒 | {now} | {stage} | {status} | {msg}")
                log_box.text("\n".join(hist[-100:]))

            res = recompile_cobol_source(cobol_text, cobol_file_name, progress_recompile)
            st.session_state.result = res
            st.session_state.pid = _cobol_program_id(res.cobol_source) or safe_pid(cobol_file_name)
            st.session_state.history = hist

        res = st.session_state.get("result")
        pid = st.session_state.get("pid", "MIGRATED")
        if res:
            env_compile_error = bool((res.repair_compile_result and is_environment_compile_error(res.repair_compile_result)) or (res.compile_result and is_environment_compile_error(res.compile_result)))
            generated = bool((res.cobol_source or "").strip())
            if res.api_limited:
                st.warning("API制限で停止しました。Compile NG扱いにはしていません。")
            elif (not res.ok) and (not generated):
                st.warning("変換未完了です。一時混雑またはAPI応答エラーによりCOBOL生成まで進んでいません。")
            elif res.compile_ok is True:
                st.success("コンパイル成功")
            elif env_compile_error:
                st.warning("コンパイル環境エラーです。COBOL生成は完了しています。gcc/GnuCOBOL環境を確認してください。")
            elif res.compile_ok is False:
                st.error("コンパイル未成功。最大2回で停止しました。")
            elif generated:
                st.info("COBOL生成済み。コンパイルは未実行です。")
            else:
                st.warning("変換未完了です。")
            if res.compile_ok is False:
                instruction_text = fix_text(res)
                st.subheader("COBOL修正指示")
                st.text_area("修正ポイント", instruction_text, height=260)
                st.download_button(
                    "COBOL修正指示をダウンロード",
                    data=instruction_text.encode("utf-8"),
                    file_name=f"{pid.lower()}_manual_fix_instruction.txt",
                    mime="text/plain",
                )
            # V27.20 NOZIP: ZIP一式ダウンロードは表示しない。
            selected_format = output_format if 'output_format' in locals() else "Free Format"
            download_cobol = to_ibm_fixed_format_checked(res.cobol_source or "")[0] if selected_format == "IBM Fixed Format" else finalize_cobol_v2740(res.cobol_source or "")
            download_suffix = "ibm_fixed" if selected_format == "IBM Fixed Format" else "converted"
            st.download_button(
                "COBOLソースTXTをダウンロード" if selected_format == "Free Format" else "IBM Fixed形式TXTをダウンロード",
                data=download_cobol.encode("utf-8"),
                file_name=f"{pid.lower()}_{download_suffix}.txt",
                mime="text/plain",
            )

def selfcheck() -> int:
    sample = """FILE IN1 INPUT
I1JSKTB    70       18      A   OCCURS 12  . * table
I1NNSU   I1JSKTB     5      P 0 . * n
I1TANK   I1JSKTB +5  6      P 2 . * t
I1KNGK   I1JSKTB +11 7      P 2 . * k
FILE OUT1 OUTPUT
O1NNSU     42        6      P 0 . * n
JOB START (S-PROC) INPUT IN1
WKJSK       W      18        A
WKNNSU   WKJSK      5        P 0
WKTANK   WKJSK +5   6        P 2
WKKNGK   WKJSK +11  7        P 2
WKJSK = I1JSKTB(I)
PUT OUT1
CALL SASUB USING('SDATE' TODAY LM NM)
"""
    pre = run_precheck(sample, "")
    p1 = stage1_prompt(sample, "TEST", pre)
    p2 = stage2_prompt(sample, "TEST", pre, "解析")
    rp = repair_prompt(sample, "001 BAD-REC.\nPROCEDURE DIVISION.\nCALL 'SASUB' USING WS-TODAY WS-LM-AREA WS-NM.", CompileResult(False, 1, "", "syntax", "cobc"), pre, "TEST", 1, "")

    group_incomplete = """IDENTIFICATION DIVISION.
PROGRAM-ID. TEST.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 WKJSK.
   05 WKNNSU PIC S9(9) COMP-3.
PROCEDURE DIVISION.
MOVE I1JSKTB(I) TO WKJSK.
END PROGRAM TEST.
"""
    group_complete = repair_group_definition_complete_from_recordmap(group_incomplete, pre)
    gd_bad_ok, gd_bad_report = validate_group_definition_complete(group_incomplete, pre)
    gd_ok, gd_report = validate_group_definition_complete(group_complete, pre)
    grain_good_ok, grain_good_report, _, _ = assignment_grain_diff(sample, group_complete, pre)
    grain_bad_ok, grain_bad_report, _, _ = assignment_grain_diff(sample, "PROCEDURE DIVISION.\nMOVE I1NNSU(I) TO WKNNSU.\nEND PROGRAM TEST.\n", pre)
    html_fixed = static_compile_repair("IDENTIFICATION DIVISION.\nPROGRAM-ID. TEST.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n01 WKJSK.\n   05 WKNNSU PIC S9(9) COMP-3.\nPROCEDURE DIVISION.\nIF WKMM \\> 3\nDISPLAY 'A'\nEND-IF\nIF WKMM \\< 3\nDISPLAY 'B'\nEND-IF\nMOVE I1JSKTB(I) TO WKJSK.\nEND PROGRAM TEST.\n", pre)
    call_bad = "PROCEDURE DIVISION.\nCALL 'SASUB' USING BY CONTENT 'SDATE'\n    BY REFERENCE TODAY\n    LM\n    NM.\nEND PROGRAM TEST.\n"
    call_repaired = repair_call_using_by_reference(call_bad)
    call_ok, _ = validate_ibm_call_using(call_repaired)
    ibm_fixed = to_ibm_fixed_format("IDENTIFICATION DIVISION.\nPROGRAM-ID. TEST.\nPROCEDURE DIVISION.\nGOBACK.\nEND PROGRAM TEST.\n")
    orphan_sample = """READ IN1
PUT OUT1
OPEN INPUT IN1 OUTPUT OUT1
CLOSE IN1 OUT1
"""
    orphan_files = orphan_file_names_from_easy(orphan_sample)
    mismatch_pre = pre
    mismatch_cobol = """IDENTIFICATION DIVISION.
PROGRAM-ID. TEST.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 WKJSK.
   05 WKNNSU PIC S9(9) COMP-3.
   05 WKTANK PIC S9(9)V9(2) COMP-3.
   05 WKKNGK PIC S9(11)V9(2) COMP-3.
01 BIGDST.
   05 BIGA PIC X(10).
   05 BIGB PIC X(10).
PROCEDURE DIVISION.
MOVE WKJSK(I) TO BIGDST.
END PROGRAM TEST.
"""
    mismatch_fixed = repair_group_move_length_mismatch_auto_expand(mismatch_cobol, mismatch_pre)
    gl_ok, gl_report, _, _ = group_move_length_validation("BIGDST = WKJSK(I)\n", mismatch_fixed, mismatch_pre)

    collision_cobol = """IDENTIFICATION DIVISION.
PROGRAM-ID. TEST.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT OUT1 ASSIGN TO OUT1.
DATA DIVISION.
FILE SECTION.
FD OUT1.
01 OUT1-RECORD PIC X(80).
PROCEDURE DIVISION.
OUT1.
    GOBACK.
END PROGRAM TEST.
"""
    collision_fixed = finalize_cobol_v2740(collision_cobol)
    collision_ok, collision_report = validate_cobol_symbol_collisions(collision_fixed)
    html_final = finalize_cobol_v2740("PROCEDURE DIVISION.\nIF WKMM \\&gt; 3\nDISPLAY 'A'\nEND-IF.\nIF WKMM \\< 3\nDISPLAY 'B'\nEND-IF.\n")
    env_jp_ok = is_environment_compile_error(CompileResult(False, 1, "", "'gcc' は、内部コマンドまたは外部コマンドとして認識されていません。", "cobc"))
    fixed_html_ok = "\\>" not in to_ibm_fixed_format("PROCEDURE DIVISION.\nIF WKMM \\> 3\nGOBACK.\nEND-IF.\n")
    move_space_variant = """IDENTIFICATION DIVISION.
PROGRAM-ID. TEST.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G1.
   05 N1 PIC S9(5) COMP-3.
PROCEDURE DIVISION.
MOVE ALL SPACES TO G1.
END PROGRAM TEST.
"""
    move_space_fixed = repair_group_initialize_for_comp3(move_space_variant)
    init_area_src = """IDENTIFICATION DIVISION.
PROGRAM-ID. TEST.
DATA DIVISION.
FILE SECTION.
FD OUT1.
01 OUT1-RECORD PIC X(80).
01 O1AREA REDEFINES OUT1-RECORD.
   05 O1A PIC X(10).
PROCEDURE DIVISION.
INITIALIZE O1AREA.
END PROGRAM TEST.
"""
    init_area_fixed = repair_initialize_redefines_area_to_move_spaces(init_area_src)
    cont_line = _ibm_fixed_physical_line("      -ABCD", 1)
    v2749_src = """IDENTIFICATION DIVISION.
PROGRAM-ID. TEST.
DATA DIVISION.
FILE SECTION.
FD IN1.
01 IN1-RECORD PIC X(80).
WORKING-STORAGE SECTION.
01 A PIC X(1).
PROCEDURE DIVISION.
READ IN1 RECORD
IF A OF IN1-RECORD \> '0'
EXIT PARAGRAPH.
END-IF.
END PROGRAM TEST.
"""
    v2749_fixed = static_compile_repair(v2749_src, pre)
    noof_ok, noof_rep = validate_noof_noexit_v2749(v2749_fixed)
    escapezero_ok = not has_compare_escape_leak_v2744(v2749_fixed)
    fdread_ok = "READ IN1 INTO IN1-RECORD" in v2749_fixed

    source_text = Path(__file__).read_text(encoding="utf-8", errors="replace")
    ok = (
        pre.ok
        and APP_VERSION == "V27.51.0-REDEFCLONE-UNIQUEPARA-COMMENTWRAP-IBMSAFE-20260706"
        and "GROUP定義" in p2
        and "対向する集団項目" in p2
        and "代入粒度" in p1
        and "GROUP定義" in p1
        and "GROUP定義欠落" in rp
        and gd_bad_ok is False
        and gd_ok is True
        and "WKTANK" in group_complete
        and "WKKNGK" in group_complete
        and "PIC S9(9)V9(2) COMP-3" in group_complete
        and "PIC S9(11)V9(2) COMP-3" in group_complete
        and grain_good_ok is True
        and grain_bad_ok is False
        and "\\>" not in html_fixed
        and "\\<" not in html_fixed
        and "IF WKMM > 3" in html_fixed
        and "IF WKMM < 3" in html_fixed
        and call_ok is True
        and "BY REFERENCE LM" in call_repaired
        and "BY REFERENCE NM" in call_repaired
        and IBM_FIXED_ADD_CBL is False
        and "CBL XREF,MAP,NUM,NSYMBOL(NATIONAL)" not in ibm_fixed
        and "IN1" in orphan_files
        and "OUT1" in orphan_files
        and "GROUP MOVE LENGTH CHECK V27.39" in source_text
        and "ORPHAN FILE" in source_text
        and "OUT1-PARA" in collision_fixed
        and collision_ok is True
        and "\\>" not in html_final
        and "\\<" not in html_final
        and "IF WKMM > 3" in html_final
        and "IF WKMM < 3" in html_final
        and env_jp_ok is True
        and fixed_html_ok is True
        and "INITIALIZE G1" in move_space_fixed
        and "MOVE SPACES TO OUT1-RECORD" in init_area_fixed
        and cont_line[6] == "-" and cont_line[7:11] == "    "
        and "gemini-2.5-pro" not in p1 + p2 + rp
    )
    print("SELFCheck OK" if ok else "SELFCheck NG")
    print("features=v27.51,redef-clone-retreat,unique-paragraph-names,comment-72col-wrap,v27.50,ibm-safe,lrecl-truth-sync,redefines-overwrite-detect,paragraph-72col-safe,history-clean,no-lrecl-default,v27.49,noof-complete,escapezero-enhanced,fdread-into-guard,noexit-complete,v27.42,movespace-variant,initialize-redefines-to-movespaces,fixed-continuation-areaa-safe,history-keep-on-download,recompile-history-append,compile2-env-detect,ibmfixed-html-finalfix,symbol-collision-check,procedure-label-auto-rename,compile-pre-gate,html-escape-final-gate,orphan-file-detect,group-move-length-check,group-move-auto-expand,group-move-keep,group-definition-complete,assignment-grain-generic,no-individual-logic,no-cbl-auto-add,call-using-byref-guard,required-open-close-guard,business-flow-guard,gemini-flash-only,no-cache,no-zip,recordmap-first,ui-clean")
    if not ok:
        print("--- group_complete ---")
        print(group_complete)
        print("--- group bad report ---")
        print(gd_bad_report)
        print("--- group good report ---")
        print(gd_report)
        print("--- grain good report ---")
        print(grain_good_report)
        print("--- grain bad report ---")
        print(grain_bad_report)
        print("--- collision fixed ---")
        print(collision_fixed)
        print("--- collision report ---")
        print(collision_report)
        print("--- html final ---")
        print(html_final)
        print("--- move space fixed ---")
        print(move_space_fixed)
        print("--- init area fixed ---")
        print(init_area_fixed)
        print("--- continuation line ---")
        print(repr(cont_line))
        return 1
    return 0

if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        raise SystemExit(selfcheck())
    streamlit_main()
