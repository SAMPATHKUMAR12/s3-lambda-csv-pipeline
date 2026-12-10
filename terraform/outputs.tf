output "input_bucket_name" {
  value       = aws_s3_bucket.this["input"].bucket
  description = "Upload CSV files here under the raw/ prefix"

}


output "output_bucket_name" {
  value       = aws_s3_bucket.this["output"].bucket
  description = "Processed JSON files land here"
}

