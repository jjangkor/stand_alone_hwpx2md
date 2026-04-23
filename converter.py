"""
pyhwp2md 라이브러리를 감싸는 변환 모듈.
이미지 → [그림] 대체 및 에러 처리 담당.
"""

import os
import re
import tempfile
from pathlib import Path


def convert_file(file_content: bytes, filename: str) -> tuple[str, str | None]:
    """
    HWP/HWPX 파일 바이트를 마크다운 문자열로 변환.

    Returns:
        (markdown_text, error_message)
        성공 시 error_message는 None, 실패 시 markdown_text는 빈 문자열.
    """
    try:
        from pyhwp2md import convert
    except ImportError:
        return "", "pyhwp2md가 설치되지 않았습니다. `pip install pyhwp2md` 를 실행하세요."

    suffix = Path(filename).suffix.lower()
    tmp_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name

        markdown = convert(tmp_path)

        # 마크다운 이미지 구문을 [그림]으로 대체
        markdown = re.sub(r'!\[.*?\]\([^)]*\)', '[그림]', markdown)

        return markdown, None

    except Exception as e:
        return "", str(e)

    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
