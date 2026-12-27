import requests
import zipfile
import io
import pandas as pd

def read_csv_from_zip(url: str, filename: str, sep: str = ';', encoding: str = 'ISO-8859-1') -> pd.DataFrame:
    """
    Downloads a ZIP file from a URL, extracts a specific CSV or TXT file, and returns it as a pandas DataFrame.

    Args:
        url (str): URL to the ZIP file.
        filename (str): Name of the file inside the ZIP to extract (e.g. 'data.csv').
        sep (str): Field separator used in the CSV file.
        encoding (str): Encoding of the file content (default is 'ISO-8859-1').

    Returns:
        pd.DataFrame: Parsed DataFrame from the file.
    
    Raises:
        requests.HTTPError: If the request to the URL fails.
        FileNotFoundError: If the file is not found inside the ZIP archive.
        ValueError: If the file is empty or cannot be parsed.
    """
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
    except requests.RequestException as e:
        raise requests.HTTPError(f"Failed to download ZIP file: {e}")

    try:
        with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
            if filename not in zf.namelist():
                raise FileNotFoundError(f"'{filename}' not found in ZIP file.")
            
            with zf.open(filename) as file:
                lines = file.read().decode(encoding).splitlines()

        if not lines:
            raise ValueError("The file is empty or could not be read.")
        
        header = lines[0].strip().split(sep)
        data = [line.strip().split(sep) for line in lines[1:]]
        return pd.DataFrame(data, columns=header)

    except Exception as e:
        raise ValueError(f"Failed to process file '{filename}' in ZIP: {e}")


        