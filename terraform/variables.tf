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