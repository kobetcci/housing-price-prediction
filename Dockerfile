FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Copy the requirements file
COPY requirements.txt .

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the source code
COPY src/ ./src/
COPY data/ ./data/
COPY models/ ./models/

# Expose the port for Gradio
EXPOSE 7860

# Command to run the application
CMD ["python", "src/app.py"]