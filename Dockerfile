# Use an official Node.js runtime as a parent image
FROM node:24.22.1-bookworm-slim

# Set the working directory
WORKDIR /src/app

# Install app dependencies
COPY package*.json ./
RUN npm install --production

# Copy the rest of the application
COPY . .

# Install Python, necessary libraries, AND upgrade openssl to patch DSA-6335 CVEs
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y \
    python3 \
    python3-venv \
    python3-pip \
    cmake \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    build-essential \
    libgl1-mesa-glx \
    openssl && \
    rm -rf /var/lib/apt/lists/*

# Create and activate Python virtual environment
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Upgrade pip and setuptools
RUN pip install --upgrade pip setuptools wheel

# Install Python packages
RUN pip install --no-cache-dir \
    azure-ai-formrecognizer==3.3.3 \
    azure-core==1.41.0 \
    docx2pdf==0.1.8 \
    indic-transliteration==2.3.82 \
    numpy==2.2.6 \
    opencv-python-headless==4.12.0.88 \
    pymupdf==1.26.4 \
    pillow==11.3.0

# Expose the port the app runs on
EXPOSE 443

# Run the web service
CMD ["node", "src/app.js"]