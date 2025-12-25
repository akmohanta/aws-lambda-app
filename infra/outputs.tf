output "dynamodb_table_name" {
  value = aws_dynamodb_table.tasks_table.name
}

output "dynamodb_table_arn" {
  value = aws_dynamodb_table.tasks_table.arn
}

output "lambda_function_name" {
  value = aws_lambda_function.taskboard_api.function_name
}
