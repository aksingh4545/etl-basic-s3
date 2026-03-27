import pandas as pd
import boto3
import os


INPUT_FILE = "sample_dataset.csv"   
OUTPUT_BUCKET = "training-output-data-bucket"
OUTPUT_PREFIX = "processed/"



def read_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".csv":
        return pd.read_csv(file_path), "csv"
    elif ext == ".json":
        return pd.read_json(file_path), "json"
    else:
        raise ValueError("Unsupported file format. Only CSV and JSON allowed.")


def write_file(df, base_name, file_type):
    output_file = f"{base_name}_processed.{file_type}"

    if file_type == "csv":
        df.to_csv(output_file, index=False)
    elif file_type == "json":
        df.to_json(output_file, orient="records", lines=True)

    return output_file


def main():
    print("Reading file dynamically...")

    df, file_type = read_file(INPUT_FILE)

    print("Original rows:", len(df))

    df = df.dropna()
    df["processed_flag"] = True
  
    print("Rows after cleaning:", len(df))

    base_name = os.path.splitext(INPUT_FILE)[0]
    processed_file = write_file(df, base_name, file_type)

    print("Uploading to S3...")

    s3 = boto3.client("s3")

    s3.upload_file(
        processed_file,
        OUTPUT_BUCKET,
        OUTPUT_PREFIX + os.path.basename(processed_file)
    )

    print("Upload successful!")


if __name__ == "__main__":
    main()