// Create one blank query per block and rename it as shown.
// First create a text parameter called ModelFolder, for example C:\gst\data\model\

// fact_state_gst
let
    Source = Csv.Document(File.Contents(ModelFolder & "fact_state_gst.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{"date", type date}, {"state_code", type text}, {"gst_crore", Int64.Type}}, "en-US")
in
    Typed

// fact_national_gst
let
    Source = Csv.Document(File.Contents(ModelFolder & "fact_national_gst.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{"date", type date}, {"metric", type text}, {"amount_crore", Int64.Type}}, "en-US")
in
    Typed

// dim_state
let
    Source = Csv.Document(File.Contents(ModelFolder & "dim_state.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{"state_code", type text}, {"state", type text}, {"type", type text}, {"region", type text}}, "en-US")
in
    Typed

// dim_date
let
    Source = Csv.Document(File.Contents(ModelFolder & "dim_date.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{"date", type date}, {"year", Int64.Type}, {"month_no", Int64.Type}, {"month", type text}, {"month_year", type text}, {"month_key", Int64.Type}, {"fiscal_year", type text}, {"fiscal_month_no", Int64.Type}, {"fiscal_quarter", type text}}, "en-US")
in
    Typed

// data_checks
let
    Source = Csv.Document(File.Contents(ModelFolder & "data_checks.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Headers
