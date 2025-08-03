# 1. 기본 이미지 설정 (Python 3.11 슬림 버전)
# 가볍고 안정적인 파이썬 환경으로 시작합니다.
FROM python:3.11-slim

# 환경 변수 설정 (설치 중 사용자 입력 방지)
ENV DEBIAN_FRONTEND=noninteractive

# 2. 시스템 패키지 업데이트 및 Node.js 설치
# Node.js LTS(20.x) 버전을 설치하고 npm을 11.5.2로 업데이트한 후 claude-code를 설치합니다.
RUN apt-get update && apt-get install -y curl gnupg \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && npm install -g npm@11.5.2 \
    && npm install -g @anthropic-ai/claude-code \
    # 이미지 용량을 줄이기 위해 설치 캐시를 정리합니다.
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# 3. 작업 디렉토리 설정
# 컨테이너 내부에서 코드가 실행될 기본 폴더를 지정합니다.
WORKDIR /app

# 4. 파이썬 라이브러리 설치
# requirements.txt를 먼저 복사하여 도커의 레이어 캐시를 활용, 빌드 속도를 높입니다.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. 프로젝트 파일 복사
# 현재 폴더의 모든 파일을 컨테이너의 /app 폴더로 복사합니다.
COPY . .

# 6. 컨테이너 실행 시 기본 명령어
# 컨테이너가 시작되면 FastAPI 애플리케이션을 실행합니다.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8003", "--reload"]