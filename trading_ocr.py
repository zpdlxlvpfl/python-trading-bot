import pyautogui
import cv2
import pytesseract
import numpy as np
import time
import re
from datetime import datetime  #  시간 기록을 위해 추가

# =================================================
# 1. Tesseract 경로
# =================================================
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# =================================================
# 2. ROI 좌표 (본인 화면에 맞게 수정)
# =================================================
ROI = {
    "x": 120,
    "y": 210,
    "w": 1200,
    "h": 45
}


# =================================================
# 3. OCR 함수
# =================================================
def read_indicator():
    screenshot = pyautogui.screenshot()
    img = np.array(screenshot)
    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

    x, y, w, h = ROI.values()
    roi = img[y:y + h, x:x + w]

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

    config = "--psm 7"
    text = pytesseract.image_to_string(thresh, config=config)

    clean_text = text.replace(",", "")
    numbers = re.findall(r"\d+\.\d{2}", clean_text)

    # 💡 백그라운드에서 오래 돌릴 때는 캡쳐화면 띄우는거 꺼야함
    # cv2.imshow("ROI_CHECK", roi)
    # cv2.waitKey(1)

    return numbers, text


# =================================================
# 4. 메인 루프 (1시간마다 메모장에 저장)
# =================================================
print("📸 지표 자동 기록 봇 시작 (1시간 주기) - 종료하려면 이 창을 닫으세요.")

# 저장할 텍스트 파일 이름
log_filename = "trading_log.txt"

try:
    while True:
        # 1. 현재 시간 가져오기
        now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 2. 화면 읽기
        numbers, raw_text = read_indicator()

        if numbers:
            # 사진의 데이터를 보면 0번째, 1번째는 Ocean 값, 2번째가 비트코인 가격(예: 72644.87)
            # 사진의 데이터를 보면 0번째, 1번째는 Ocean 값, 2번째가 비트코인 가격(예: 72644.87)
            ocean_val = numbers[0] if len(numbers) > 0 else "N/A"
            price_val = numbers[2] if len(numbers) > 2 else "N/A"

            # 메모장에 적을 문구 조립 (예: [2024-03-05 13:30:00] 가격: 72644.87 | Ocean: 0.00 | 전체: [...])
            log_line = f"[{now_time}] 가격: {price_val} | Ocean: {ocean_val} | 전체데이터: {numbers}\n"

            # 화면(콘솔)에도 출력해서 잘 돌아가는지 확인
            print(log_line.strip())

            # 3. 텍스트 파일(메모장)에 한 줄 쓰기 (append 모드인 'a' 사용)
            with open(log_filename, "a", encoding="utf-8") as file:
                file.write(log_line)

        else:
            error_line = f"[{now_time}] 지표를 읽지 못했습니다.\n"
            print(error_line.strip())
            with open(log_filename, "a", encoding="utf-8") as file:
                file.write(error_line)

        # 4. 다음 실행까지 대기
        # 3600초 = 1시간 / 600초 = 10분
        print("⏳ 다음 기록까지 1시간 대기 중...\n")
        time.sleep(3600)



except KeyboardInterrupt:
    print("\n봇이 종료되었습니다.")