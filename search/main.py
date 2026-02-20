import csv
from io import StringIO
import logging
from collections import Counter

logging.basicConfig(level=logging.INFO)

def load_data(file_obj, target_column, category):
    try:
        _file = file_obj.read().decode('utf-8')
        file_like_object = StringIO(_file)

        delimeter = detect_delimiter(file_like_object)
        new_csv = convert_to_csv(file_like_object, delimeter)

        reader = csv.reader(new_csv)
    
        target_column_index, header = find_index_in_header(new_csv, target_column)

        try:
            antall_dict, matching_rows = antall(reader, category, target_column_index)
        except IndexError:
           return {"message": "This error occures because of the file. Please provide a csv like file or an actual .csv file with correct amount of columns."}
        
        if category not in antall_dict:

            example_content = list(antall_dict.keys())[:10]
            return {
                "message": "Content not found. Make sure to type the content exactly like in the file. (including uppercse letters)",
                "content": f" Here are som examples of content in '{header[target_column_index]}' column:",
                "example_content" : example_content
            }
    
        return {
        "message": f"Found {antall_dict[category]} row(s) with column '{header[target_column_index]}', and content '{category}'",
        "matching_rows": matching_rows,
        "header" : header
        }

    except Exception as e:
        logging.error(f"Error processing file: {e}")
        return {"message": str(e)}
    

def antall(reader, category, index):
    
    matching_rows = []
    antall_dict = {}

    new_category = category.strip()

    for row in reader:

        cell_value = row[index]

        if cell_value == new_category:
            matching_rows.append(row)
        
        antall_dict[cell_value] = antall_dict.get(cell_value, 0) + 1

    return antall_dict, matching_rows

def detect_delimiter(file_like):
    """
    Detect the delimiter in a given file by analyzing the first few lines.
    
    Returns:
    str: The most likely detected delimiter, or raises an error if none is found.
    """
    # Read a few lines from the StringIO object
    sample_lines = [file_like.readline() for _ in range(10)]  # Increased sample size for better accuracy
    # Reset the pointer to the start of the StringIO object
    file_like.seek(0)
    
    # Define possible delimiters
    delimiters = [',', '\t', ';', '|', ':']
    delimiter_counts = Counter()

    # Count occurrences of each delimiter in each line
    for line in sample_lines:
        for delim in delimiters:
            delimiter_counts[delim] += line.count(delim)


    # Find the most common delimiter that isn't a space
    most_likely_delimiter, count = delimiter_counts.most_common(1)[0]

    # Verify that the most likely delimiter splits at least some lines
    if most_likely_delimiter in delimiters and count > 0:
        return most_likely_delimiter
    else:
        raise ValueError("Could not detect a suitable delimiter. Ensure the file has a consistent format.")


def find_index_in_header(file_like, target_column):
    # Reset the pointer to the start of the file-like object
    file_like.seek(0)
    
    # Use csv.reader to read the file
    reader = csv.reader(file_like)
    header = next(reader)  # Retrieve the first row as the header
    
    target_column_lower = target_column.strip().lower()
    header_lower = [col.lower() for col in header]

    if target_column_lower in header_lower:
        index = header_lower.index(target_column_lower)
        return index, header
    else:
        raise ValueError(f"'{target_column}' not found in header. Header: {header}")
    
def convert_to_csv(input_data, delimiter):
    # Define the path for the output CSV file with commas as separators
    output_data = StringIO()
    
    # Read the original file-like input data and write to the output StringIO
    input_data.seek(0)  # Ensure we start reading from the beginning of input_data
    reader = csv.reader(input_data, delimiter=delimiter)
    writer = csv.writer(output_data, quotechar='"', quoting=csv.QUOTE_ALL)  # Wrap each field in double quotes

    for row in reader:

        while len(row) < 7:
            row.append('')
        
        writer.writerow(row)  # Write each row as comma-separated with quotes around each field
    

    # Reset the pointer of output_data to the start for reading if needed
    output_data.seek(0)
    return output_data





def one_key(file_obj, *keys):
    try:
        # Read the file and prepare for CSV processing
        _file = file_obj.read().decode('utf-8')
        file_like_object = StringIO(_file)

        delimeter = detect_delimiter(file_like_object)
        new_csv = convert_to_csv(file_like_object, delimeter)

        reader = csv.reader(new_csv)
        header = next(reader)


        # Perform search based on the number of keys
        if len(keys) == 1:
            matching_rows = find_matching_keys1(reader, keys[0])
            return {
                "message": f"Found {len(matching_rows)} row(s) with '{keys[0]}'",
                "matching_rows": matching_rows,
                "header": header
            }
        else:
            matching_rows = find_matching_keys_multiple(reader, keys)
            return {
                "message": f"Found {len(matching_rows)} row(s) with keys {', '.join(keys)}",
                "matching_rows": matching_rows,
                "header": header
            }

    except Exception as e:
        logging.error(f"Error processing file: {e}")
        return {"message": str(e)}


def find_matching_keys1(reader, key1):
    matching_rows = []
    for row in reader:
        if key1 == "":  # If the key is empty, check for exact empty string match
            if any(el == "" for el in row):
                matching_rows.append(row)
        else:
            if any(key1 in el for el in row):
                matching_rows.append(row)
    return matching_rows



def find_matching_keys_multiple(reader, keys):
    matching_rows = []
    for row in reader:
        # Check if all keys (including empty ones) match in the row
        if all(
            any(el == "" if key == "" else key in el for el in row)  # Handle empty keys and normal keys
            for key in keys
        ):
            matching_rows.append(row)
    return matching_rows

