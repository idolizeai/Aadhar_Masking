try:
    from azure.core.credentials import AzureKeyCredential
    from azure.ai.formrecognizer import DocumentAnalysisClient
    import fitz  # PyMuPDF
    import cv2  # opencv-python
    import numpy as np
    print("All packages are installed correctly.")
except ImportError as e:
    print("Error: "+e)
