variable "aws_region" {
  description = "The AWS region to deploy resources in"
  type        = string
  default     = "eu-central-1"

}

variable "project_name" {
  description = "prefix for all resources created by this project"
  type        = string
  default     = "csv-pipeline"
}

variable "owner" {
  description = "The owner of the resources"
  type        = string
  default     = "sam"
}




variable "required_columns" {
  description = "Comma-separated column names every uploaded CSV must contain"
  type        = string
  default     = "order_id,product,quantity"
}

variable "lambda_timeout" {
  description = "Lambda timeout in seconds"
  type        = number
  default     = 30
}

variable "log_retention_days" {
  description = "How long CloudWatch keeps Lambda logs"
  type        = number
  default     = 14
}


variable "notification_email" {
  description = "Email address that receives success/failure notifications"
  type        = string
}