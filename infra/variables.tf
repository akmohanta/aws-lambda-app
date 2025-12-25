variable "aws_region" {
  type        = string
  description = "AWS region"
  default     = "ap-south-2"
}

variable "aws_profile" {
  type        = string
  description = "AWS CLI profile name"
  default     = "default"
}

variable "table_name" {
  type        = string
  description = "DynamoDB table name"
  default     = "taskboard_tasks"
}

variable "lambda_function_name" {
    type        = string
    description = "Name of the Lambda function"
    default     = "taskboard_api"
}