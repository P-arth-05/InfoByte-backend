# 1. Use an official Python runtime as a parent image (matching your local env)
FROM python:3.12-slim

# 2. Prevent Python from writing .pyc files to disk and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy only the requirements file first to leverage Docker cache
COPY requirements.txt .

# 5. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 6. Install Playwright OS dependencies and the Chromium browser
RUN python -m playwright install chromium --with-deps

# 7. Copy the rest of your backend code into the container
COPY . .

# 8. Expose the port Hugging Face expects
EXPOSE 7860

# 9. Define the command to run the application on port 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
