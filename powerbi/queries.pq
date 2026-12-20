dim_date
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\dim_date.parquet"))
in
    Source

dim_borough
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\dim_borough.parquet"))
in
    Source

dim_activity
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\dim_activity.parquet"))
in
    Source

dim_channel
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\dim_channel.parquet"))
in
    Source

dim_status
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\dim_status.parquet"))
in
    Source

fct_service_requests
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\fct_service_requests.parquet"))
in
    Source

fct_information_requests_daily
let
    Source = Parquet.Document(File.Contents(ExportFolder & "\fct_information_requests_daily.parquet"))
in
    Source