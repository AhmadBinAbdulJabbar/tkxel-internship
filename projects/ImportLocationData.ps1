$server = ".\SQLEXPRESS"
$database = "HammerDropDB"
$connStr = "Server=$server;Database=$database;Integrated Security=True;TrustServerCertificate=True;"

function BulkInsert($connStr, $table, $dt) {
    $opts = [System.Data.SqlClient.SqlBulkCopyOptions]::KeepIdentity
    $bulk = New-Object System.Data.SqlClient.SqlBulkCopy($connStr, $opts)
    $bulk.DestinationTableName = $table
    $bulk.BulkCopyTimeout = 600
    $bulk.BatchSize = 1000
    foreach ($col in $dt.Columns) {
        $bulk.ColumnMappings.Add($col.ColumnName, $col.ColumnName) | Out-Null
    }
    $bulk.WriteToServer($dt)
    $bulk.Close()
    Write-Host "  Inserted $($dt.Rows.Count) rows into $table"
}

# --- Countries ---
Write-Host "Importing Countries..."
$csvC = Import-Csv "C:\Users\AHMAD\Desktop\learning-dotnet\projects\HammerDrop-Auction-App\SeedData\countries.csv"
$dtC = New-Object System.Data.DataTable
"id","name","currency","currency_name","currency_symbol","tld","native","region","region_id","subregion_id","nationality","timezones","latitude","longitude","emoji","emojiU" | ForEach-Object { $dtC.Columns.Add($_) | Out-Null }
foreach ($r in $csvC) {
    $row = $dtC.NewRow()
    $row["id"]              = [int]$r.id
    $row["name"]            = $r.name
    $row["currency"]        = $r.currency
    $row["currency_name"]   = $r.currency_name
    $row["currency_symbol"] = $r.currency_symbol
    $row["tld"]             = $r.tld
    $row["native"]          = $r.native
    $row["region"]          = $r.region
    $row["region_id"]       = if ($r.region_id -ne '') { [int]$r.region_id } else { [DBNull]::Value }
    $row["subregion_id"]    = if ($r.subregion_id -ne '') { [int]$r.subregion_id } else { [DBNull]::Value }
    $row["nationality"]     = $r.nationality
    $row["timezones"]       = $r.timezones
    $row["latitude"]        = if ($r.latitude -ne '') { [double]$r.latitude } else { [DBNull]::Value }
    $row["longitude"]       = if ($r.longitude -ne '') { [double]$r.longitude } else { [DBNull]::Value }
    $row["emoji"]           = $r.emoji
    $row["emojiU"]          = $r.emojiU
    $dtC.Rows.Add($row)
}
BulkInsert $connStr "Countries" $dtC

# --- States ---
Write-Host "Importing States..."
$csvS = Import-Csv "C:\Users\AHMAD\Desktop\learning-dotnet\projects\HammerDrop-Auction-App\SeedData\states.csv"
$dtS = New-Object System.Data.DataTable
"id","name","country_id","country_code","country_name","latitude","longitude" | ForEach-Object { $dtS.Columns.Add($_) | Out-Null }
foreach ($r in $csvS) {
    $row = $dtS.NewRow()
    $row["id"]           = [int]$r.id
    $row["name"]         = $r.name
    $row["country_id"]   = [int]$r.country_id
    $row["country_code"] = $r.country_code
    $row["country_name"] = $r.country_name
    $row["latitude"]     = if ($r.latitude -ne '') { [double]$r.latitude } else { [DBNull]::Value }
    $row["longitude"]    = if ($r.longitude -ne '') { [double]$r.longitude } else { [DBNull]::Value }
    $dtS.Rows.Add($row)
}
BulkInsert $connStr "States" $dtS

# --- Cities ---
Write-Host "Importing Cities (this may take a minute)..."
$csvCi = Import-Csv "C:\Users\AHMAD\Desktop\learning-dotnet\projects\HammerDrop-Auction-App\SeedData\cities.csv"
$dtCi = New-Object System.Data.DataTable
"id","name","state_id","state_code","state_name","country_id","country_code","country_name","latitude","longitude","WikiDataId" | ForEach-Object { $dtCi.Columns.Add($_) | Out-Null }
foreach ($r in $csvCi) {
    $row = $dtCi.NewRow()
    $row["id"]           = [int]$r.id
    $row["name"]         = $r.name
    $row["state_id"]     = [int]$r.state_id
    $row["state_code"]   = $r.state_code
    $row["state_name"]   = $r.state_name
    $row["country_id"]   = [int]$r.country_id
    $row["country_code"] = $r.country_code
    $row["country_name"] = $r.country_name
    $row["latitude"]     = if ($r.latitude -ne '') { [double]$r.latitude } else { [DBNull]::Value }
    $row["longitude"]    = if ($r.longitude -ne '') { [double]$r.longitude } else { [DBNull]::Value }
    $row["WikiDataId"]   = $r.wikiDataId
    $dtCi.Rows.Add($row)
}
BulkInsert $connStr "Cities" $dtCi

Write-Host "Done! All location data imported successfully."
