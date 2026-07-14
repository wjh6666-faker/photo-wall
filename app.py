"""
============================================================
🖼️ 共享照片墙 —— Flask 后端
============================================================
所有设备看到的照片一致（存在服务器 uploads/ 文件夹）

启动：python app.py
访问：http://localhost:5000
============================================================
"""
import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

PASSWORD = "666888"  # 🔑 上传/删除需要这个密码


@app.route("/")
def index():
    """照片墙主页"""
    return render_template("photo.html")


@app.route("/api/verify", methods=["POST"])
def verify():
    """验证密码（不上传文件）"""
    pwd = request.form.get("password", "")
    if pwd == PASSWORD:
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "密码错误！"}), 403


@app.route("/uploads/<filename>")
def serve_photo(filename):
    """返回照片文件"""
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/api/photos")
def list_photos():
    """返回所有照片列表（按时间倒序）"""
    photos = []
    for fname in os.listdir(UPLOAD_FOLDER):
        if fname.endswith((".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp")):
            path = os.path.join(UPLOAD_FOLDER, fname)
            stat = os.stat(path)
            photos.append({
                "filename": fname,
                "url": f"/uploads/{fname}",
                "size": stat.st_size,
                "time": stat.st_mtime,
                "datetime": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
            })
    photos.sort(key=lambda x: x["time"], reverse=True)
    return jsonify(photos)


@app.route("/api/upload", methods=["POST"])
def upload():
    """上传照片（需要密码）"""
    pwd = request.form.get("password", "")
    if pwd != PASSWORD:
        return jsonify({"ok": False, "error": "密码错误！"}), 403

    files = request.files.getlist("photos")
    if not files:
        return jsonify({"ok": False, "error": "没有选择文件"}), 400

    uploaded = []
    for f in files:
        if f.filename == "":
            continue
        # 生成唯一文件名，保留原始扩展名
        ext = os.path.splitext(f.filename)[1] or ".jpg"
        new_name = f"{uuid.uuid4().hex}{ext}"
        f.save(os.path.join(UPLOAD_FOLDER, new_name))
        uploaded.append(new_name)

    return jsonify({"ok": True, "uploaded": len(uploaded)})


@app.route("/api/delete", methods=["POST"])
def delete():
    """删除照片（需要密码）"""
    pwd = request.form.get("password", "")
    if pwd != PASSWORD:
        return jsonify({"ok": False, "error": "密码错误！"}), 403

    filename = request.form.get("filename", "")
    if not filename:
        return jsonify({"ok": False, "error": "缺少文件名"}), 400

    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        os.remove(path)
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "文件不存在"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
