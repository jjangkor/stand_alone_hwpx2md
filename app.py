"""
HWPX → MD 변환기 (Streamlit 스탠드얼론 앱)
사용법: streamlit run app.py
"""

import io
import zipfile
from pathlib import Path

import streamlit as st

from converter import convert_file

# ── 페이지 설정 ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HWPX → MD 변환기",
    page_icon="📄",
    layout="wide",
)

# uploader_key: 파일 업로더를 초기화할 때 key를 바꿔 강제 재렌더링
if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0


def reset_app() -> None:
    st.session_state["uploader_key"] += 1
    st.session_state.pop("results", None)


# ── 사이드바: 설정 ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ 설정")

    output_folder = st.text_input(
        "저장 폴더 경로",
        placeholder="예: C:\\Users\\jjang\\Documents\\markdown",
        help="변환된 파일을 자동 저장할 폴더 경로 (폴더 저장 옵션 활성화 시 사용)",
    )

    st.subheader("출력 옵션")
    opt_individual = st.checkbox("개별 파일 다운로드", value=True)
    opt_zip = st.checkbox("ZIP으로 묶어 다운로드", value=True)
    opt_folder = st.checkbox("지정 폴더에 저장", value=False)

    if opt_folder and not output_folder:
        st.warning("저장 폴더 경로를 위에 입력해 주세요.")

    st.divider()
    if st.button("🔄 초기화", use_container_width=True, key="reset_sidebar"):
        reset_app()
        st.rerun()

# ── 메인 영역 ──────────────────────────────────────────────────────────────────
st.title("📄 HWPX → MD 변환기")
st.caption("HWP / HWPX 파일을 마크다운(.md)으로 변환합니다.")

uploaded_files = st.file_uploader(
    "변환할 파일을 선택하거나 드래그앤드롭 하세요",
    type=["hwp", "hwpx"],
    accept_multiple_files=True,
    key=f"uploader_{st.session_state['uploader_key']}",
)

if uploaded_files:
    st.info(f"📁 {len(uploaded_files)}개 파일 선택됨")

convert_clicked = st.button(
    "🔄 변환 시작",
    type="primary",
    use_container_width=True,
    disabled=not uploaded_files,
)

# ── 변환 실행 ──────────────────────────────────────────────────────────────────
if convert_clicked and uploaded_files:
    results = []
    progress = st.progress(0, text="변환 준비 중...")

    for i, file in enumerate(uploaded_files):
        progress.progress(i / len(uploaded_files), text=f"변환 중: {file.name}")
        content = file.read()
        markdown, error = convert_file(content, file.name)
        results.append(
            {
                "filename": file.name,
                "md_filename": Path(file.name).stem + ".md",
                "markdown": markdown,
                "error": error,
                "success": error is None,
            }
        )

    progress.progress(1.0, text="✅ 변환 완료!")
    st.session_state["results"] = results

# ── 결과 표시 ──────────────────────────────────────────────────────────────────
if "results" in st.session_state:
    results: list[dict] = st.session_state["results"]
    success_list = [r for r in results if r["success"]]
    fail_list = [r for r in results if not r["success"]]

    _, reset_col = st.columns([5, 1])
    with reset_col:
        if st.button("🔄 초기화", key="reset_results"):
            reset_app()
            st.rerun()

    # 요약 지표
    c1, c2, c3 = st.columns(3)
    c1.metric("전체 파일", len(results))
    c2.metric("변환 성공", len(success_list))
    c3.metric("변환 실패", len(fail_list))

    st.divider()

    # ── 일괄 다운로드 버튼들 ────────────────────────────────────────────────────
    if success_list:
        btn_cols = []
        if opt_zip:
            btn_cols.append("zip")
        if opt_folder:
            btn_cols.append("folder")

        if opt_zip:
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                for r in success_list:
                    zf.writestr(r["md_filename"], r["markdown"].encode("utf-8"))
            zip_buffer.seek(0)
            st.download_button(
                label=f"⬇️ 전체 ZIP 다운로드  ({len(success_list)}개)",
                data=zip_buffer,
                file_name="converted_markdown.zip",
                mime="application/zip",
                use_container_width=True,
            )

        if opt_folder:
            if not output_folder:
                st.warning("⚠️ 사이드바에서 저장 폴더 경로를 먼저 입력해 주세요.")
            elif st.button("📁 지정 폴더에 저장", use_container_width=True):
                folder = Path(output_folder)
                try:
                    folder.mkdir(parents=True, exist_ok=True)
                    saved_paths = []
                    for r in success_list:
                        out_path = folder / r["md_filename"]
                        out_path.write_text(r["markdown"], encoding="utf-8")
                        saved_paths.append(str(out_path))
                    st.success(
                        f"✅ {len(saved_paths)}개 파일 저장 완료\n\n"
                        + "\n".join(f"• {p}" for p in saved_paths)
                    )
                except Exception as e:
                    st.error(f"❌ 폴더 저장 실패: {e}")

    # ── 실패 파일 목록 ──────────────────────────────────────────────────────────
    if fail_list:
        with st.expander(f"❌ 변환 실패 파일 목록 ({len(fail_list)}개)", expanded=True):
            for r in fail_list:
                st.error(f"**{r['filename']}** — {r['error']}")

    st.divider()

    # ── 파일별 결과 ─────────────────────────────────────────────────────────────
    st.subheader("파일별 결과")

    for idx, r in enumerate(results):
        icon = "✅" if r["success"] else "❌"
        with st.expander(f"{icon} {r['filename']}", expanded=False):
            if r["success"]:
                col_preview, col_btn = st.columns([4, 1])

                with col_btn:
                    if opt_individual:
                        st.download_button(
                            label="⬇️ 다운로드",
                            data=r["markdown"].encode("utf-8"),
                            file_name=r["md_filename"],
                            mime="text/markdown",
                            key=f"dl_{idx}_{r['filename']}",
                            use_container_width=True,
                        )

                with col_preview:
                    preview_text = r["markdown"]
                    if len(preview_text) > 4000:
                        preview_text = preview_text[:4000] + "\n\n…(이하 생략)"
                    st.code(preview_text, language="markdown")
            else:
                st.error(f"변환 실패: {r['error']}")
