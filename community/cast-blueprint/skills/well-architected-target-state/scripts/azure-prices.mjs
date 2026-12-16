// Pull current Azure retail (list) prices for the target-state services — public, read-only API, no account.
//
// Usage:  node azure-prices.mjs [region] [engine]
//   region  Azure armRegionName, default "eastus" (e.g. westeurope, uksouth).
//   engine  managed-database engine, default "postgresql" (backward compatible):
//             postgresql  Azure Database for PostgreSQL – Flexible Server   (output key "postgres")
//             mysql       Azure Database for MySQL – Flexible Server        (output key "mysql")
//             sqlserver   Azure SQL Database (single DB / elastic pool)     (output key "sqlserver")
//           Aliases: postgres, pg, mssql, sql-server, azure-sql.
// Output: one JSON object on stdout, one key per service; the database key is named after the engine as above.
//   Example: node azure-prices.mjs westeurope mysql > az.json
const region = process.argv[2] || "eastus";
const engineArg = (process.argv[3] || "postgresql").toLowerCase();
const ALIASES = { postgresql: "postgresql", postgres: "postgresql", pg: "postgresql", mysql: "mysql",
                  sqlserver: "sqlserver", "sql-server": "sqlserver", mssql: "sqlserver", "azure-sql": "sqlserver" };
const engine = ALIASES[engineArg];
if (!engine) { console.error(`Unknown engine "${process.argv[3]}". Use postgresql (default), mysql or sqlserver.`); process.exit(2); }

const DB = {
  postgresql: ["postgres",  `serviceName eq 'Azure Database for PostgreSQL' and armRegionName eq '${region}' and priceType eq 'Consumption' and contains(productName,'Flexible Server')`],
  mysql:      ["mysql",     `serviceName eq 'Azure Database for MySQL' and armRegionName eq '${region}' and priceType eq 'Consumption' and contains(productName,'Flexible Server')`],
  sqlserver:  ["sqlserver", `serviceName eq 'SQL Database' and armRegionName eq '${region}' and priceType eq 'Consumption'`],
};
const [dbKey, dbFilter] = DB[engine];

const Q = {
  containerApps: `serviceName eq 'Azure Container Apps' and armRegionName eq '${region}' and priceType eq 'Consumption'`,
  [dbKey]:       dbFilter,
  redis:         `serviceName eq 'Redis Cache' and armRegionName eq '${region}' and priceType eq 'Consumption'`,
  blob:          `serviceName eq 'Storage' and armRegionName eq '${region}' and priceType eq 'Consumption' and productName eq 'Blob Storage' `,
  frontDoor:     `serviceName eq 'Azure Front Door Service' and priceType eq 'Consumption'`,
  staticWeb:     `serviceName eq 'Azure App Service' and priceType eq 'Consumption' and contains(productName,'Static Web')`,
  keyVault:      `serviceName eq 'Key Vault' and armRegionName eq '${region}' and priceType eq 'Consumption'`,
  acr:           `serviceName eq 'Container Registry' and armRegionName eq '${region}' and priceType eq 'Consumption'`,
  logAnalytics:  `serviceName eq 'Log Analytics' and armRegionName eq '${region}' and priceType eq 'Consumption'`,
};
const out = {};
for (const [k, f] of Object.entries(Q)) {
  let url = `https://prices.azure.com/api/retail/prices?api-version=2023-01-01-preview&$filter=${encodeURIComponent(f)}`;
  const items = [];
  for (let i = 0; url && i < 8; i++) {
    const r = await fetch(url); if (!r.ok) { out[k] = { error: r.status }; break; }
    const j = await r.json(); items.push(...j.Items); url = j.NextPageLink;
  }
  if (!out[k]) out[k] = items.map(x => ({ p: x.productName, s: x.skuName, m: x.meterName, u: x.unitOfMeasure, price: x.retailPrice, t: x.type, from: x.effectiveStartDate?.slice(0,10), region: x.armRegionName }));
}
console.log(JSON.stringify(out));
