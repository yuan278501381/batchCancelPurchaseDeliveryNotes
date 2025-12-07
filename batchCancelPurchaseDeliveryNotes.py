import os
import uuid

# ================= 配置 =================
START_ID = 44337
END_ID = 44750
CHUNK_SIZE = 500  # 每 100 张单据存为一个文件（安全阈值）


# =======================================

def generate_payload_files():
    # 生成单据列表
    doc_entries = list(range(START_ID, END_ID + 1))
    total = len(doc_entries)
    print(f"准备生成 {total} 张单据的取消报文...")

    # 分片处理
    for i in range(0, total, CHUNK_SIZE):
        chunk = doc_entries[i:i + CHUNK_SIZE]
        batch_index = (i // CHUNK_SIZE) + 1
        filename = f"batch_payload_{batch_index}.txt"

        # 定义 Boundary
        boundary = f"batch_{uuid.uuid4()}"
        changeset = f"changeset_group_{batch_index}"

        content = []

        # Batch Header
        content.append(f"--{boundary}")
        content.append(f"Content-Type: multipart/mixed;boundary={changeset}")
        content.append("")

        # 循环生成内部请求
        for idx, doc_entry in enumerate(chunk):
            content.append(f"--{changeset}")
            content.append("Content-Type: application/http")
            content.append("Content-Transfer-Encoding: binary")
            content.append(f"Content-ID: {idx + 1}")
            content.append("")
            content.append(f"POST /b1s/v2/PurchaseDeliveryNotes({doc_entry})/Cancel HTTP/1.1")
            content.append("")  # 请求体后的空行
            content.append("")  # 确保分隔

        # 结尾
        content.append(f"--{changeset}--")
        content.append(f"--{boundary}--")

        # === 核心修改点 ===
        # 1. 将列表合并为字符串，强制使用 \r\n
        final_string = "\r\n".join(content)

        # 2. 使用 'wb' (Write Binary) 模式，而非 'w'
        #    这能防止 Windows 自动把 \n 变成 \r\n，从而导致双重回车
        with open(filename, "wb") as f:
            f.write(final_string.encode('utf-8'))

        print(f"✅ [文件]{fi}  生成完毕: {filename}")

if __name__ == "__main__":
    generate_payload_files()