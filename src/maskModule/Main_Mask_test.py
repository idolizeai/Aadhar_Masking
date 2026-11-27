from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
import base64
import fitz
import re
import cv2
from PIL import Image
import numpy as np
import math
import sys
import json
import os
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
from docx2pdf import convert

 
 
endpoint = "https://tcl-aidoc-prod-cfab.cognitiveservices.azure.com/"
key = "506ac7696a6c4e05b266b24d1c375c71"
 
def read_image_with_pil(img_path):
    img=Image.open(img_path)
    img_array=np.array(img)
    opencv_img=cv2.cvtColor(img_array,cv2.COLOR_RGB2BGR)
    return opencv_img
def delete_file(file_path):
    if os.path.exists(file_path):
        os.remove(file_path)
    else:
        raise FileNotFoundError(f"File '{file_path}' does not exist.")
 
def base64_to_file(base64_string, output_file_path):
    try:
        file_data = base64.b64decode(base64_string)

        dir_name = os.path.dirname(output_file_path)
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)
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
    return pdf_fitz_instance
 
def draw_quadilateral_image(image_instance, points):
    pts = np.array(points, np.int32)
    pts = pts.reshape((-1, 1, 2))
    color = (0, 0, 0)
    image_instance = cv2.fillPoly(image_instance, [pts], color)
    return image_instance
 
def check_pattern_of_already_masked(string):
    pattern = r'\b(?:X{4}\s?X{0,4}|X{4}\sX{4})\b'
    return bool(re.search(pattern, string))


def transliterate_hindi_to_english(hindi_text):
    # Transliterate Hindi text to Roman script (English characters)
    transliterated_text = transliterate(hindi_text, sanscript.DEVANAGARI, sanscript.ITRANS)
    return transliterated_text


def check_doc_is_aadhar(result):
    Aadhar_flag=False
    decision_flag=False
    Aadhar_keywords_list=['government of india','aadhar','uidai','unique identification authority of india']
    non_aadhar_keyword_list=['digilocker']
    for keyword in non_aadhar_keyword_list:
        if keyword in result.lower():
            Aadhar_flag=False
            decision_flag=True
            break
    if decision_flag == True:
        return Aadhar_flag
    for keyword in Aadhar_keywords_list:
        if keyword in result.lower():
            Aadhar_flag=True
            decision_flag=True
            break
    return Aadhar_flag


def ranges_intersect(start1, end1, start2, end2):
    return start1 <= end2 and start2 <= end1


def calculate_centroid(polygon):

    x_coords = [point[0] for point in polygon]
    y_coords = [point[1] for point in polygon]
    centroid_x = sum(x_coords) / len(polygon)
    centroid_y = sum(y_coords) / len(polygon)
    return (centroid_x, centroid_y)



def calculate_polygon_area(polygon):
    """
    Calculate the area of a polygon using the shoelace formula.
 
    Parameters:
    - polygon: List of points, where each point is a list or tuple [x, y]
 
    Returns:
    - area: Absolute value of the area of the polygon
    """
    n = len(polygon)
    area = 0.0
    for i in range(n):
        x_i, y_i = polygon[i]
        x_next, y_next = polygon[(i + 1) % n]  # Wrap around to the first point
        area += x_i * y_next - x_next * y_i
    return abs(area) / 2.0


def are_colinear(p1, p2, p3, tolerance=30): # 1e-6):


    # Calculate area of triangle formed by the three points
    area = abs(
        0.5 * (
            p1[0]*(p2[1] - p3[1]) +
            p2[0]*(p3[1] - p1[1]) +
            p3[0]*(p1[1] - p2[1])
        )
    )
    # print(area)
    return area < tolerance

def check_intersection(word1_polygon, word2_polygon, word3_polygon):
    centroid1 = calculate_centroid(word1_polygon)
    centroid2 = calculate_centroid(word2_polygon)
    centroid3 = calculate_centroid(word3_polygon)

    area_of_word1=calculate_polygon_area(word1_polygon)
    five_percent_area_of_word1=area_of_word1*0.05


    if are_colinear(centroid1, centroid2, centroid3, tolerance=five_percent_area_of_word1):
 
 
        return True
    else:

        return False

def word_to_array(word,constant):
    array = [
    [word.polygon[0].x * constant, word.polygon[0].y * constant],
    [word.polygon[1].x * constant, word.polygon[1].y * constant],
    [word.polygon[2].x * constant, word.polygon[2].y * constant],
    [word.polygon[3].x * constant, word.polygon[3].y * constant]
]
    return array
def chcek_small_area_in_big(small_area,big_area,constant):

    if small_area[0][0]>big_area[0][0] and small_area[0][1]>big_area[0][1]-3 and small_area[1][0]<big_area[1][0] and small_area[1][1]<big_area[1][1]+3:

        return True
    else:

        return False



def check_key_on_left_side(cordinates,unit,words,constant):
    check_on_left_side=False
    keys=["webtop","loan","contract","mobile"]
    distance = math.sqrt(pow((cordinates[1][0] - cordinates[0][0]), 2) + pow((cordinates[1][1] - cordinates[0][1]), 2))
    total_distance=distance*unit
    x2 =  cordinates[0][0]-total_distance
    x2 = round(x2)

    cordinates[0][0] = cordinates[3][0] = x2
    
    for key in keys:
        for word in words:
            if key.lower() in word.content.lower():
          
                arr=word_to_array(word,constant)
                check_on_left_side= chcek_small_area_in_big(arr,cordinates,constant)
                break
    return check_on_left_side



def convert_to_pdf(file_path):
 
    
    file_extension = os.path.splitext(file_path)[1].lower()


    
    if file_extension == ".docx":
        # print(file_path)
        convert(file_path)
        pdf_path = file_path.replace('.docx', '.pdf')

        
    elif file_extension == ".xlsx":
        convert(file_path)
        # wb = excel.Workbooks.Open(file_path)
        # pdf_path = file_path.replace('.xlsx', '.pdf')
        # wb.ExportAsFixedFormat(0, pdf_path)  # 0 for PDF
        # wb.Close()
        

    # return pdf_path


def Process_Data(result, input_path, output_path):
    try:
        is_image = False
        Page_Count = 0
 
        if ".PDF" in input_path.upper():
            constant = 72.3
            pdf_fitz_instance = fitz.open(input_path)
        elif "TIFF" in input_path.upper() or "TIF" in input_path.upper() or "BMP" in input_path.upper() or "PNG" in input_path.upper() or "JPEG" in input_path.upper() or "JPG" in input_path.upper():
            
            image = cv2.imread(input_path)
            if image is None:
                try:
                    image=read_image_with_pil(input_path)
                except Exception as e:
                    raise RuntimeError(f"image is not decodable beacuse of missing color pallete, to be handled manually")
            is_image = True
            constant = 1

        # elif input_path.endswith(".docx") or input_path.endswith(".xlsx"):    
        #     input_path = convert_to_pdf(input_path)
        #     constant = 72.3
        #     pdf_fitz_instance = fitz.open(input_path)
        
 
        chhar_ke_do = []
        barah_ka_ek = []
        already_masked = []
        page_number = -1
        Page_Count = len(result.pages)
        check_on_same_axis='NA'


        for page in result.pages:
            page_number += 1
            index_for_word = -1
            page_words = page.words
            just_mask=False
            vid_cr = 4
            for word in page_words:
                index_for_word += 1
                if "vid" in word.content.lower():
                    vid_cr=0
                if vid_cr <4:
                    vid_cr+=1
                    continue
                if not is_four_digit_string(page_words[index_for_word].content.strip()):
                    just_mask=False
                try:
                    first_condition=False
                    try:
                        if is_four_digit_string(page_words[index_for_word].content.strip()) and is_four_digit_string(page_words[index_for_word+1].content.strip()) and  is_four_digit_string(page_words[index_for_word+2].content.strip()) :
                            first_condition=True

                        if (page_words[index_for_word].content, page_words[index_for_word+1].content) in chhar_ke_do:
                            just_mask=False
                         
                    except Exception as e:
                        first_condition=False
                    if first_condition==True and just_mask==False:

                        first_word = page_words[index_for_word]
                        second_word = page_words[index_for_word+1]
                        third_word = page_words[index_for_word+2]
                        
                        # print(f"first_word={first_word.content}, second_word={second_word.content}, third_word={third_word.content}")
                        points_of_first_word = word_to_array(first_word,constant)
                        points_of_second_word = word_to_array(second_word,constant)
                        points_of_third_word = word_to_array(third_word,constant)

                        points_of_first_word_temp = word_to_array(first_word,constant)

                        # check all boxes have same y axis
                        check_on_same_axis=check_intersection(points_of_first_word,points_of_second_word,points_of_third_word)
                        if not check_on_same_axis:
                            # print("Not On Same Axis")
                            continue
                            # pass
                                                
                        check_key_on_left_side_flag=check_key_on_left_side(points_of_first_word_temp,4.5,page_words,constant)
                        if check_key_on_left_side_flag == True:
                            continue

                        chhar_ke_do.append((first_word.content, second_word.content))
                        just_mask=True
                        if ".pdf" in input_path.lower():
                            pdf_fitz_instance=draw_quadilateral_pdf(pdf_fitz_instance, page_number, points_of_first_word)
                            pdf_fitz_instance=draw_quadilateral_pdf(pdf_fitz_instance, page_number, points_of_second_word)
                        elif is_image:
                            image = draw_quadilateral_image(image, points_of_first_word)
                            image = draw_quadilateral_image(image, points_of_second_word)
                       
                    elif (is_tweleve_digit_string(page_words[index_for_word].content.strip()) or page_words[index_for_word].content in barah_ka_ek )and just_mask==False:
                        just_mask=True
                        barah_ka_ek.append(page_words[index_for_word].content)
                        first_word = page_words[index_for_word]
                        points_of_first_word = word_to_array(first_word,constant)

                        points_of_first_word_temp = word_to_array(first_word,constant)

                        check_key_on_left_side_flag=check_key_on_left_side(points_of_first_word_temp,1.5,page_words,constant)
                        if check_key_on_left_side_flag == True:
                            continue

                        points_of_first_word = return_crdnt_8digit(points_of_first_word)
                       
                        if ".pdf" in input_path.lower():
                            pdf_fitz_instance=draw_quadilateral_pdf(pdf_fitz_instance, page_number, points_of_first_word)
                        elif is_image:
                            image = draw_quadilateral_image(image, points_of_first_word)
                   
                    elif "xxxx" in page_words[index_for_word].content.strip().lower():
                        already_masked.append(page_words[index_for_word])
 
                except Exception as e:
                    raise ValueError(f"{str(e)}")
       
        if ".pdf" in input_path.lower():
           
            pdf_fitz_instance.save(output_path)
        elif is_image:
            cv2.imwrite(output_path, image)


        return chhar_ke_do, barah_ka_ek, already_masked, Page_Count,check_on_same_axis
    except Exception as e:
        raise RuntimeError(f"{str(e)}")
 
 
if __name__ == "__main__":
    try:
        # input_data = json.loads(sys.stdin.read())
 
 
        # system_name = input_data['system_name']
        # request_id = input_data['request_id']
        # filename = input_data['filename']
        # filedata = input_data['filedata']
 
 
        # print(filename)
               
        # textSplit = filename.split(".")
        # extention_Str=textSplit[-1]
        # filename = filename.replace(extention_Str, "")
        # filename = re.sub(r'[^A-Za-z0-9]', '', filename )
 
 
        fileAddress=r"C:\Users\admin\Downloads\image002.png"
        outputAddress=r"C:\Users\admin\Downloads\image002_masked.png"
        # fileAddress=sys.argv[1]
        # outputAddress=sys.argv[2]
 
 
        FormateFalg = True
 
        if ".PDF" not in fileAddress.upper() and ".TIFF" not in fileAddress.upper() and ".TIF" not in fileAddress.upper() and ".BMP" not in fileAddress.upper() and ".PNG" not in fileAddress.upper() and ".JPEG" not in fileAddress.upper() and ".JPG" not in fileAddress.upper() and ".DOCX" not in fileAddress.upper() and ".XLSX" not in fileAddress.upper():
            FormateFalg = False
 
        if FormateFalg:
            try:
 
                # base64_to_file(filedata, fileAddress)
 
 
                if ".DOCX" in fileAddress.upper():
                    convert_to_pdf(fileAddress)
                    outputAddress = outputAddress.replace(".docx",".pdf")      
                    fileAddress = fileAddress.replace(".docx",".pdf")  
                    # print(convert_to_pdf)
 
 
                elif ".XLSX" in fileAddress.upper():
                    # convert_to_pdf(fileAddress)                  
                    outputAddress = outputAddress.replace(".xlsx",".pdf")
                    fileAddress = fileAddress.replace(".docx",".pdf")  
 
 
 
                result = analyze_read(fileAddress)
                english_content=transliterate_hindi_to_english(result.content)
 
                # print(english_Content)
 
                Aadhar_flag=check_doc_is_aadhar(english_content)
 
 
 
                if result:
                    chhar_ke_do, barah_ka_ek, already_masked, PagesCount ,check_on_same_axis= Process_Data(result, fileAddress, outputAddress)
 
                    maskedBase64 = file_to_base64(outputAddress)
 
 
                    status = ''
                    if chhar_ke_do:
                        status='P'
                    elif barah_ka_ek:
                        status='P'
                    elif already_masked:
                        status = 'M'
                        maskedBase64 = 'Already Masked'
                    else:
                        status = 'X'
                        maskedBase64 = 'Unmasked Aadhar Not Found'
 
 
 
 
                    # delete_file(fileAddress)
                    # delete_file(outputAddress)
 
                    print(json.dumps({
                        'result': maskedBase64,
                        'Status': status,
                        'PageCount': PagesCount
                    }))
                else:
                    raise ValueError("Failed to analyze the document")
            except Exception as e:
                # delete_file(fileAddress)
                # print(str(e))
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
 
 