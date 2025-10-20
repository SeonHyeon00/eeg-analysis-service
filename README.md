# 🧠 EEG Emotion Analysis Service (FastAPI)

EEG 신호를 기반으로 Positive와 Active 감정 지표를 산출하는 REST API입니다.
인간 EEG로 사전학습된 Patched Brain Transformer (PBT) 모델을 반려견 EEG에 미세 조정(fine-tuning)하여, 감정 상태를 정량적으로 추정할 수 있도록 구현했습니다.

## 📌 주요 특징

⚡ FastAPI 기반 RESTful 서비스 구조
📁 Excel EEG 파일 업로드만으로 자동 분석 수행
🧩 Welch PSD 기반 특징 추출 + Transformer 추론
🧠 Dummy 모드 지원 (가중치 없이 로컬 테스트 가능)
🪄 Static UI(index.html) 로 브라우저 테스트 가능
🐳 Docker 실행 지원

## 📂 폴더 구조
```bash
EEG-ANALYSIS-SERVICE/
├─ eeg_model/
│  ├─ PatchedBrainTransformer/     # 원본 Transformer 코드 (참조)
│  └─ pbt_dogready_state.pth       # fine-tuned 모델 가중치 (Git LFS 관리)
├─ static/
│  ├─ index.html                   # 간단한 파일 업로드 UI
│  └─ style.css
├─ eeg_analyzer.py                 # EEG 전처리 및 추론 로직
├─ main.py                         # FastAPI 엔트리 포인트
├─ requirements.txt                # 의존성 패키지 목록
├─ .gitignore
├─ LICENSE
└─ README.md
```

## ⚙️ 설치 및 실행 방법
### 1️⃣ 환경 구성
```bash
# 가상환경 생성 및 활성화
python -m venv .venv
.venv\Scripts\activate   # (Windows)
# source .venv/bin/activate  (Mac/Linux)

# 패키지 설치
pip install -r requirements.txt
```
requirements.txt 주요 패키지:
fastapi, uvicorn[standard], torch, numpy, pandas, scipy
openpyxl, jinja2, python-multipart

## 2️⃣ 실행 (로컬)
✅ 모델 가중치 포함 실행
```bash
uvicorn main:app --reload
```
🧩 Dummy 모드 실행 (모델 없이 테스트)
```bash
set EEG_DUMMY=1        # Windows PowerShell → $env:EEG_DUMMY="1"
uvicorn main:app --reload
```
앱 시작 시 메시지가 출력되면 더미 모드로 실행된 것입니다.
```text
>> EEGAnalyzer initialized (dummy=True)
```



## 🔌 API 사용법
▶ `POST /analyze/`
EEG 데이터를 업로드하면 감정 지표를 반환합니다.

요청 예시
```bash
curl -X POST "http://127.0.0.1:8000/analyze/" \
     -F "file=@sample.xlsx"
```

응답 예시
```json
{
  "filename": "sample.xlsx",
  "positive_percent": 72.8,
  "active_percent": 46.3,
  "message": "Positive 72.8% | Active 46.3%"
}
```
요청 형식

`file`: Excel(.xlsx / .xls)

파일 내 데이터: EEG 시간-신호 형식, 하나의 시트만 사용

## 🧠 분석 파이프라인 요약
| 단계                 | 설명                                            |
| ------------------ | --------------------------------------------- |
| 1️⃣ 데이터 로드         | 업로드된 Excel 파일을 판다스로 로드하여 수치 행렬화               |
| 2️⃣ 전처리            | NaN → 0, 표준화(mean=0, std=1), 시퀀스 길이 113으로 리샘플 |
| 3️⃣ Welch PSD 분석   | 0.5–45Hz 주파수 대역별 파워 계산                        |
| 4️⃣ 상대 대역 파워 계산    | α, θ, β, γ 비율로부터 **활동성(Active%)** 산출          |
| 5️⃣ Transformer 추론 | PBT 모델 Softmax 확률 기반 **긍정성(Positive%)** 계산    |

## 📦 모델 및 가중치 관리
### Patched Brain Transformer (PBT)
원본 소스: [timonkl/PatchedBrainTransformer](https://github.com/timonkl/PatchedBrainTransformer) (GitHub)
본 프로젝트에서는 구조를 참고하여 EEG 시퀀스 입력에 맞게 수정 및 fine-tuning 수행
원저작자의 오픈소스 라이선스를 준수하며, 코드 내 주석에 출처 명시

### Git LFS로 가중치 관리
```bash
git lfs install
git lfs track "*.pth" "*.pt"
git add .gitattributes
```

### 🐳 Docker로 실행 (옵션)
```bash
docker build -t eeg-analysis-api .
docker run -p 8000:8000 eeg-analysis-api
```

## 🧩 Static UI 미리보기

간단한 HTML 인터페이스(static/index.html)에서 EEG 파일 업로드 가능.
브라우저에서 결과를 실시간으로 확인할 수 있습니다.

## 🧪 테스트 코드 (추가 예정)

`/analyze` 엔드포인트 응답 검증
dummy 모드 정상 작동 여부
PSD 계산 및 표준화 로직 단위 테스트

## 🌐 Web UI (Static HTML Preview)

EEG 파일을 브라우저에서 바로 업로드하고 결과를 확인할 수 있습니다.
FastAPI 서버와 연동되어 /analyze/ 엔드포인트로 요청을 보냅니다.

### 📸 미리보기

기능 요약
  Excel 파일 업로드 (.xlsx, .xls)
  서버로 업로드 요청 → JSON 응답 수신
  결과(Positive%, Active%)를 실시간 표시

## 📜 출처 및 라이선스
### 📚 참고 및 기반 코드

Patched Brain Transformer (PBT)
→ [timonkl/PatchedBrainTransformer](https://github.com/timonkl/PatchedBrainTransformer) (GitHub)

MIT License 기반 오픈소스 코드 일부 구조를 참조하여 EEG 분석용으로 재구성했습니다.

Welch PSD Method
→ [scipy.signal.welch](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html) 공식 문서

### 📝 라이선스
본 프로젝트는 MIT License를 따릅니다.
자세한 내용은 LICENSE 파일을 참고하세요.
```yaml
MIT License © 2025 Sunhyeon Park
```

## 👤 Author
Seonhyeon Park (박선현)
📧 oneuldo9090@gmail.com
📘 [GitHub Profile](https://github.com/SeonHyeon00/SeonHyeon00)
