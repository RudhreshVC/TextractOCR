import boto3

client = boto3.client('textract',region_name='us-east-1')

# image to read text from
with open('DL.jpg', 'rb') as file:
    img_test = file.read()
    bytes_test = bytearray(img_test)

response = client.analyze_document(Document={'Bytes': bytes_test},FeatureTypes = ['TABLES'])
#print(response)

blocks = response['Blocks']
#print(blocks)


# text = ""
# for block in blocks:
#     if block['BlockType'] == 'WORD':
#         text += block['Text'] + "\n"
# #print(text)

# If you are processing a form document, this will extract Key-Value Pairs from your document
def get_kv_map(blocks):
    key_map = {}
    value_map = {}
    block_map = {}
    for block in blocks:
        block_id = block['Id']
        block_map[block_id] = block
        if block['BlockType'] == "KEY_VALUE_SET" and 'KEY' in block['EntityTypes']:
            key_map[block_id] = block
        # else:
        #     value_map[block_id] = block
    return key_map, value_map, block_map

# # Extracting LINES from an Image
# def get_lines(blocks):
#     line_map = {}
#     block_map = {}
#     confidence_map = {}
#     for block in blocks:
#         block_id = block['Id']
#         block_map[block_id] = block
#         if block['BlockType'] == "LINE":
#             line_map[block_id] = block['Text']
#             confidence_map[block_id] = block['Confidence']
#         else:
#             block_map[block_id] = block
#     return line_map, block_map, confidence_map

#print(get_kv_map(blocks))

# lines, blocks, confidences = get_lines(blocks)

# for line in lines:
#     print(f"Text: {lines[line]} Confidence: {confidences[line]}")



def extract_dl_info_from_lines(blocks):
   
    dl_number = None
    name = None
    
    lines = [block for block in blocks if block['BlockType'] == 'LINE' and 'Text' in block]
    
    # Find DL Number by looking for a line starting with "DL. No."
    for line in lines:
        if line['Text'].startswith('DL. No.'):
            dl_number = line['Text'].replace('DL. No.', '').strip()
            break
            
    # Find Name by finding the "Name" label and then looking for the value below it.
    name_label_block = None
    for line in lines:
        if line['Text'] == 'Name':
            name_label_block = line
            break
            
    if name_label_block:
        name_label_geo = name_label_block['Geometry']['BoundingBox']
        
        candidate_values = []
        for line in lines:
            # Skip the label block itself
            if line['Id'] == name_label_block['Id']:
                continue
            
            line_geo = line['Geometry']['BoundingBox']
            
            # Check if the line is below the label and horizontally aligned
            is_below = line_geo['Top'] > name_label_geo['Top']
            is_aligned = abs(line_geo['Left'] - name_label_geo['Left']) < 0.05 # 5% tolerance
            
            if is_below and is_aligned:
                # Calculate vertical distance to find the closest one
                distance = line_geo['Top'] - name_label_geo['Top']
                candidate_values.append((distance, line['Text']))
        
        if candidate_values:
            # The closest value below the label is likely the correct one
            candidate_values.sort()
            name = candidate_values[0][1]

    return dl_number, name

dl_no, person_name = extract_dl_info_from_lines(blocks)

if dl_no:
    print(f"DL No.: {dl_no}")
else:
    print("DL No. not found.")

if person_name:
    print(f"Name: {person_name}")
else:
    print("Name not found.")



