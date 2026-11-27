import os
input_folder_path=r"C:\Users\pragy\Downloads\saMPLS"
output_folder_path=r"C:\Users\pragy\Downloads\op"

for file in os.listdir(input_folder_path):
    file_path = os.path.join(input_folder_path, file)
    output_file_path = os.path.join(output_folder_path, file)
    # run python code and pass two arguments
    os.system(fr'python "C:\Users\pragy\OneDrive\Desktop\TATA API V5\TATA API V5\src\maskModule\Main_Mask_test.py" "{file_path}" "{output_file_path}"')

# file_path=r"C:\Users\anand\Downloads\FW_ AADHAR NUMBER SAMPLING\shared image (3).jpg"
# output_file_path=r"C:\Users\anand\Downloads\FW_ AADHAR NUMBER SAMPLING_OP\shared image (3).jpg"

#C:\Users\pragy\OneDrive\Desktop\TATA API V5\TATA API V5\src\maskModule\Main_Mask_test.py

