import os
from fastapi import FastAPI, File, Form, UploadFile
app = FastAPI()
UPLOAD_FOLDER = 'storage/documents'
@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    extension = document.filename.split(".")[1]

    if extension not in ["pdf", "doc", "docx", "ppt", "pptx"]:
        return {
            "success": False,
            "message": "File type is not allowed",
        }

    file_path = os.path.join(
        UPLOAD_FOLDER,
        document.filename,
    )

    content = await document.read()

    with open(file_path, "wb") as output_file:
        output_file.write(content)

    return {
        "success": True,
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "file_path": file_path,
        },
    }


# Phần 1. Phát hiện lỗi
# Sinh viên phải chỉ ra tối thiểu năm lỗi:

# Cách lấy phần mở rộng file.
    # extension = document.filename.split(".")[1]

# Không tạo thư mục lưu trữ.
    # UPLOAD_FOLDER = 'storage/documents'

# Không kiểm tra file rỗng.
    # content = await document.read() sau đó ghi thẳng output_file.write(content) nên nếu file rỗng thì vẫn được lưu

# Không kiểm tra kích thước file.
    # Chưa thiết lập kiểu tra kích thước file

# Không chuẩn hóa mã môn học.
    # Cần dùng upper() để chuẩn hóa mã môn học

# Không kiểm tra loại tài liệu.
    # Code hiện tại chưa có kiểm tra loại tài liệu

# Nguy cơ ghi đè file.
    # Cần tạo tên file duy nhất bằng uuid

# Nguy cơ sử dụng tên file không an toàn.
    # Không nên lấy trực tiếp document.filename làm đường dẫn trực tiếp


# Phần 2. Sửa source code

from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, File, Form, UploadFile, status
from fastapi.responses import JSONResponse

app = FastAPI()

UPLOAD_FOLDER = Path('storage/documents')
MAX_FILE = 10 * 1024 * 1024
ALLOW_EXTENSIONS = {'.pdf', '.doc', '.docx', '.ppt', '.pptx'}
ALLOW_DOCUMENT_TYPES = {'lecture', 'assignment', 'reference'}

@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    title = title.strip()
    if not title:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'Title must not be empty'
            }
        )

    course_code = course_code.strip().upper()
    if not course_code:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'Course code must not be empty'
            }
        )

    if document_type not in ALLOW_DOCUMENT_TYPES:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'Document type is not allowed'
            }
        )

    original_filename = document.filename
    if not original_filename:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'File name is invalid'
            }
        )
    
    extension = Path(original_filename).suffix.lower()
    if extension not in ALLOW_EXTENSIONS:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'File type is not allowed'
            }
        )

    content = await document.read()

    if len(content) == 0:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'File must not be empty'
            }
        )

    if len(content) > MAX_FILE:
        return JSONResponse (
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'success': False,
                'message': 'File size must not exceed 10 MB'
            }
        )

    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    save_filename = f'{uuid4()}{extension}'

    file_path = UPLOAD_FOLDER / save_filename

    with open(file_path, "wb") as output_file:
        output_file.write(content)

    return {
        "success": True,
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "file_path": file_path,
        },
    }