import os

import requests
from dotenv import load_dotenv
from flask import Flask, abort, render_template, request

load_dotenv()
app = Flask(__name__)

MOCK_PROJECTS = [
    {"id": "raspberry-pi-ai-car", "name": "Raspberry Pi 5 AI 自走車", "summary": "結合鏡頭、車道辨識與即時控制的智慧自走車。", "description": "以 Raspberry Pi 5 為核心，透過影像串流辨識道路標線與障礙物，並將推論結果轉為即時馬達控制指令。", "category": "AI 與機器人", "image": "https://images.unsplash.com/photo-1487887235947-a955ef187fcc?auto=format&fit=crop&w=1200&q=80", "link": ""},
    {"id": "esp32-drone", "name": "ESP32 無人機", "summary": "以 ESP32 打造兼具姿態感測與遙測能力的微型無人機。", "description": "學生團隊整合飛行控制、IMU 感測器與 Wi-Fi 遙測介面，完成低成本、可擴充的自主飛行平台。", "category": "嵌入式系統", "image": "https://images.unsplash.com/photo-1506947411487-a56738267384?auto=format&fit=crop&w=1200&q=80", "link": ""},
    {"id": "yolo-object-detection", "name": "YOLO 物件辨識", "summary": "以 YOLO 模型進行即時多類別物件偵測與統計。", "description": "針對校園常見情境建立資料集、訓練辨識模型，並以儀表板呈現即時偵測框、信心度與分類統計。", "category": "人工智慧", "image": "https://images.unsplash.com/photo-1555949963-aa79dcee981c?auto=format&fit=crop&w=1200&q=80", "link": ""},
    {"id": "ai-dog-monitor", "name": "AI 狗狗監視系統", "summary": "辨識狗狗活動狀態，協助飼主遠端掌握毛孩日常。", "description": "系統以攝影機偵測狗狗位置與活動，當出現異常靜止或離開指定區域時推送通知，讓照護更即時。", "category": "智慧生活", "image": "https://images.unsplash.com/photo-1558788353-f76d92427f16?auto=format&fit=crop&w=1200&q=80", "link": ""},
    {"id": "iot-smart-home", "name": "IoT 智慧家庭", "summary": "串接感測器與雲端儀表板的居家環境控制系統。", "description": "以溫濕度、照明與門窗感測資料驅動自動化規則，使用者可從網頁查看狀態並遠端控制家電。", "category": "物聯網", "image": "https://images.unsplash.com/photo-1558002038-1055907df827?auto=format&fit=crop&w=1200&q=80", "link": ""},
    {"id": "mobile-app", "name": "APP 手機應用程式", "summary": "以使用者需求出發，設計校園服務整合手機應用程式。", "description": "從使用者訪談到互動原型，整合活動、通知與資訊查詢功能，打造簡潔易用的校園行動服務體驗。", "category": "行動應用", "image": "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?auto=format&fit=crop&w=1200&q=80", "link": ""},
]


def projects():
    """Return published Notion projects, or local examples when Notion is not configured."""
    token = os.getenv("NOTION_TOKEN")
    data_source_id = os.getenv("NOTION_DATA_SOURCE_ID")
    if not token and not data_source_id and not os.getenv("RENDER"):
        return MOCK_PROJECTS
    if not token or not data_source_id:
        raise RuntimeError("Missing Notion configuration")

    rows, cursor = [], None
    while True:
        body = {"filter": {"property": "Status", "select": {"equals": "Published"}}}
        if cursor:
            body["start_cursor"] = cursor
        response = requests.post(
            f"https://api.notion.com/v1/data_sources/{data_source_id}/query",
            headers={"Authorization": f"Bearer {token}", "Notion-Version": "2025-09-03"},
            json=body, timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        for record in data["results"]:
            properties = record["properties"]

            def text(key, field_type):
                return "".join(item["plain_text"] for item in properties[key][field_type])

            def safe_url(key):
                value = properties[key]["url"] or ""
                return value if value.startswith("https://") else ""

            summary = text("Summary", "rich_text")
            rows.append({
                "id": record["id"], "name": text("Name", "title"), "summary": summary,
                "description": summary,
                "category": (properties["Category"]["select"] or {}).get("name", "未分類"),
                "image": safe_url("ImageURL"), "link": safe_url("Link"),
            })
        if not data.get("has_more"):
            return rows
        cursor = data["next_cursor"]


@app.route("/")
def index():
    try:
        all_rows = projects()
    except requests.HTTPError as error:
        app.logger.error('Notion query failed (HTTP %s)', error.response.status_code if error.response is not None else 'unknown')
        abort(503)
    except requests.RequestException as error:
        app.logger.error('Notion query failed: %s', type(error).__name__)
        abort(503)
    except KeyError as error:
        app.logger.error('Notion response missing an expected field (KeyError)')
        abort(503)
    except (TypeError, ValueError, IndexError) as error:
        app.logger.error('Notion response invalid: %s', type(error).__name__)
        abort(503)
    except RuntimeError:
        app.logger.error('Notion configuration incomplete: both NOTION_TOKEN and NOTION_DATA_SOURCE_ID are required')
        abort(503)

    query = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    normalized_query = query.casefold()
    rows = [
        row for row in all_rows
        if normalized_query in (row["name"] + row["summary"] + row["description"]).casefold()
        and (not category or row["category"] == category)
    ]
    return render_template(
        "index.html", rows=rows, categories=sorted({row["category"] for row in all_rows}),
        q=query, cat=category, detail=False,
    )


@app.route("/project/<id>")
def detail(id):
    try:
        row = next((project for project in projects() if project["id"] == id), None)
    except requests.HTTPError as error:
        app.logger.error('Notion query failed (HTTP %s)', error.response.status_code if error.response is not None else 'unknown')
        abort(503)
    except requests.RequestException as error:
        app.logger.error('Notion query failed: %s', type(error).__name__)
        abort(503)
    except KeyError as error:
        app.logger.error('Notion response missing an expected field (KeyError)')
        abort(503)
    except (TypeError, ValueError, IndexError) as error:
        app.logger.error('Notion response invalid: %s', type(error).__name__)
        abort(503)
    except RuntimeError:
        app.logger.error('Notion configuration incomplete: both NOTION_TOKEN and NOTION_DATA_SOURCE_ID are required')
        abort(503)
    if not row:
        abort(404)
    return render_template("index.html", rows=[row], categories=[], q="", cat="", detail=True)


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run()

