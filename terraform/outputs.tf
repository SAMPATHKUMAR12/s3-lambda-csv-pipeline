output "input_bucket_name" {
  value       = aws_s3_bucket.this["input"].bucket
  description = "Upload CSV files here under the raw/ prefix"

}


output "output_bucket_name" {
  value       = aws_s3_bucket.this["output"].bucket
  description = "Processed JSON files land here"
}

output "lambda_function_name" {
  value = aws_lambda_function.processor.function_name
}

output "log_group_name" {
  value = aws_cloudwatch_log_group.lambda.name
}


output "sns_topic_arn" {
  value = aws_sns_topic.notifications.arn
}