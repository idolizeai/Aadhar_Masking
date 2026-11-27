# %%
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
import base64
import fitz
import re
import cv2
import numpy as np
import math
import sys
import json
import os
 
#endpoint = "https://tcl-aidoc-prod-cfab.cognitiveservices.azure.com/"
#key = "506ac7696a6c4e05b266b24d1c375c71"
 
 
endpoint = "https://tcl-aidoc-prod-cfab.cognitiveservices.azure.com/"
key = "506ac7696a6c4e05b266b24d1c375c71"
 
 
def delete_file(file_path):
    if os.path.exists(file_path):
        os.remove(file_path)
    else:
        raise FileNotFoundError(f"File '{file_path}' does not exist.")
 
def base64_to_file(base64_string, output_file_path):
    try:
        file_data = base64.b64decode(base64_string)
        with open(output_file_path, 'wb') as file:
            file.write(file_data)
    except Exception as e:
        raise ValueError(f"{str(e)}")
 
def file_to_base64(file_path):
    try:
        with open(file_path, 'rb') as file:
            file_data = file.read()
        base64_string = base64.b64encode(file_data).decode('utf-8')
        return base64_string
    except Exception as e:
        raise ValueError(f"{str(e)}")
 
def return_crdnt_8digit(cordinates):
    distance = math.sqrt(pow((cordinates[1][0] - cordinates[0][0]), 2) + pow((cordinates[1][1] - cordinates[0][1]), 2))
    distance_8_digit = (distance / 3) * 2
    x2 = distance_8_digit + cordinates[0][0]
    x2 = round(x2)
    cordinates[1][0] = cordinates[2][0] = x2
    return cordinates
 
def format_bounding_box(bounding_box):
    if not bounding_box:
        return "N/A"
    return ", ".join(["[{}, {}]".format(p.x, p.y) for p in bounding_box])
 
def file_to_readed(file_path):
    try:
        with open(file_path, "rb") as file:
            readed = file.read()
        return readed
    except Exception as e:
        raise IOError(f"{str(e)}")
 
def is_four_digit_string(s):
    return bool(re.match(r'^\d{4}$', s))
 
def is_tweleve_digit_string(s):
    return bool(re.match(r'^\d{12}$', s))
 
def analyze_read(file_path):
    b64_content = file_to_readed(file_path)
    if not b64_content:
        raise ValueError("Failed to read file content")
 
    document_analysis_client = DocumentAnalysisClient(endpoint=endpoint, credential=AzureKeyCredential(key))
    poller = document_analysis_client.begin_analyze_document("prebuilt-read", b64_content)
    result = poller.result()
    return result
 
def draw_quadilateral_pdf(pdf_fitz_instance, page_number, points):
    shape = pdf_fitz_instance[page_number].new_shape()
    shape.draw_polyline(points)
    shape.finish(color=fitz.utils.getColor("black"), fill=fitz.utils.getColor("black"))
    shape.commit()
 
def draw_quadilateral_image(image_instance, points):
    pts = np.array(points, np.int32)
    pts = pts.reshape((-1, 1, 2))
    color = (0, 0, 0)
    image_instance = cv2.fillPoly(image_instance, [pts], color)
    return image_instance
 
def check_pattern_of_already_masked(string):
    pattern = r'\b(?:X{4}\s?X{0,4}|X{4}\sX{4})\b'
    return bool(re.search(pattern, string))
 
def Process_Data(result, input_path, output_path):
    try:
        is_image = False
        Page_Count = 0
 
        if ".PDF" in input_path.upper():
            constant = 72.3
            pdf_fitz_instance = fitz.open(input_path)
        elif "TIFF" in input_path.upper() or "TIF" in input_path.upper() or "BMP" in input_path.upper() or "PNG" in input_path.upper() or "JPEG" in input_path.upper() or "JPG" in input_path.upper():
            image = cv2.imread(input_path)
            is_image = True
            constant = 1
 
        chhar_ke_do = []
        barah_ka_ek = []
        already_masked = []
        page_number = -1
        Page_Count = len(result.pages)
       
        for page in result.pages:
            page_number += 1
            index_for_word = -1
            page_words = page.words
            just_mask=False
            for word in page_words:
                index_for_word += 1
                if not is_four_digit_string(page_words[index_for_word].content.strip()):
                    just_mask=False
                try:
                    first_condition=False
                    try:
                        if is_four_digit_string(page_words[index_for_word].content.strip()) and is_four_digit_string(page_words[index_for_word+1].content.strip()) and  is_four_digit_string(page_words[index_for_word+2].content.strip()) :
                            first_condition=True
                            # print("here")
                    except Exception as e:
                        first_condition=False
                    if first_condition==True and just_mask==False:
                        just_mask=True
                        chhar_ke_do.append((page_words[index_for_word], page_words[index_for_word+1]))
                        first_word = page_words[index_for_word]
                        second_word = page_words[index_for_word+1]
                        points_of_first_word = [
                            [first_word.polygon[0].x * constant, first_word.polygon[0].y * constant],
                            [first_word.polygon[1].x * constant, first_word.polygon[1].y * constant],
                            [first_word.polygon[2].x * constant, first_word.polygon[2].y * constant],
                            [first_word.polygon[3].x * constant, first_word.polygon[3].y * constant]
                        ]
                        points_of_second_word = [
                            [second_word.polygon[0].x * constant, second_word.polygon[0].y * constant],
                            [second_word.polygon[1].x * constant, second_word.polygon[1].y * constant],
                            [second_word.polygon[2].x * constant, second_word.polygon[2].y * constant],
                            [second_word.polygon[3].x * constant, second_word.polygon[3].y * constant]
                        ]
                       
                        if ".pdf" in input_path.lower():
                            draw_quadilateral_pdf(pdf_fitz_instance, page_number, points_of_first_word)
                            draw_quadilateral_pdf(pdf_fitz_instance, page_number, points_of_second_word)
                        elif is_image:
                            image = draw_quadilateral_image(image, points_of_first_word)
                            image = draw_quadilateral_image(image, points_of_second_word)
                       
                    elif is_tweleve_digit_string(page_words[index_for_word].content.strip()) and just_mask==False:
                        just_mask=True
                        barah_ka_ek.append(page_words[index_for_word])
                        first_word = page_words[index_for_word]
                        points_of_first_word = [
                            [first_word.polygon[0].x * constant, first_word.polygon[0].y * constant],
                            [first_word.polygon[1].x * constant, first_word.polygon[1].y * constant],
                            [first_word.polygon[2].x * constant, first_word.polygon[2].y * constant],
                            [first_word.polygon[3].x * constant, first_word.polygon[3].y * constant]
                        ]
                        points_of_first_word = return_crdnt_8digit(points_of_first_word)
                       
                        if ".pdf" in input_path.lower():
                            draw_quadilateral_pdf(pdf_fitz_instance, page_number, points_of_first_word)
                        elif is_image:
                            image = draw_quadilateral_image(image, points_of_first_word)
                   
                    elif "XXXX" in page_words[index_for_word].content.strip():
                        already_masked.append(page_words[index_for_word])
                except Exception as e:
                    raise ValueError(f"{str(e)}")
       
        if ".pdf" in input_path.lower():
            pdf_fitz_instance.save(output_path)
        elif is_image:
            cv2.imwrite(output_path, image)
       
        return chhar_ke_do, barah_ka_ek, already_masked, Page_Count
    except Exception as e:
        raise RuntimeError(f"{str(e)}")
 
 
 
if __name__ == "__main__":
    try:
        input_data = json.loads(sys.stdin.read())
        system_name = input_data['system_name']
        request_id = input_data['request_id']
        filename = input_data['filename']
        filedata = input_data['filedata']

        fileAddress = 'src/maskModule/DMS_Document/' + filename
        outputAddress = 'src/maskModule/DMS_Document/Masked_' + filename

        FormateFalg = True

        if ".PDF" not in fileAddress.upper() and ".TIFF" not in fileAddress.upper() and ".TIF" not in fileAddress.upper() and ".BMP" not in fileAddress.upper() and ".PNG" not in fileAddress.upper() and ".JPEG" not in fileAddress.upper() and ".JPG" not in fileAddress.upper(): 
            FormateFalg = False

        if FormateFalg:
            try:
                base64_to_file(filedata, fileAddress)
                result = analyze_read(fileAddress)
                
                if result:
                    chhar_ke_do, barah_ka_ek, already_masked, PagesCount = Process_Data(result, fileAddress, outputAddress)
                    maskedBase64 = file_to_base64(outputAddress)

                    status = ''
                    if chhar_ke_do:
                        status = 'P'
                    elif barah_ka_ek:
                        status = 'P'
                    elif already_masked:
                        status = 'U'
                        maskedBase64 = 'Aadhaar Image Found But Already Masked'
                    else:
                        status = 'S'
                        maskedBase64 = 'Aadhaar Image Not Found'

                    delete_file(fileAddress)
                    delete_file(outputAddress)

                    print(json.dumps({
                        'result': maskedBase64,
                        'Status': status,
                        'PageCount': PagesCount
                    }))
                else:
                    raise ValueError("Failed to analyze the document")
            except Exception as e:
                print(json.dumps({
                    'result': f'{str(e)}',
                    'Status': 'E',
                    'PageCount': 0
                }))
        else:
            print(json.dumps({
                'result': 'File Format Is Incorrect',
                'Status': 'E',
                'PageCount': 0
            }))
    except Exception as e:
        print(json.dumps({
            'result': f'{str(e)}',
            'Status': 'E',
            'PageCount': 0
        }))
