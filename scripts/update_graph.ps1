<#
.SYNOPSIS
  Refresh the CaloLens Graphify knowledge graph and run health diagnostics.
#>
$ErrorActionPreference = "Stop"

Write-Host "[1/2] Updating Graphify AST graph..." -ForegroundColor Cyan
graphify update .

Write-Host "[2/2] Running Graphify multigraph diagnostics..." -ForegroundColor Cyan
graphify diagnose multigraph --graph graphify-out/graph.json

Write-Host "Graphify update complete. Outputs in graphify-out/." -ForegroundColor Green
