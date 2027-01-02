/** Run with EKPHRASIS_ROOT pointing to the test checkout after Kleisis materialization. */
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { test } from "node:test";

const root = resolve(import.meta.dirname, "../..");
const renderer = process.env.EKPHRASIS_ROOT;
assert.ok(renderer, "Set EKPHRASIS_ROOT to the Ekphrasis checkout used by CI");
const packagePath = resolve(renderer, "package.json");
const require = createRequire(packagePath);
const { parse, parseAllDocuments, stringify } = require("yaml");

// Bundle the renderer in memory so the test uses its TypeScript implementation and dependencies.
const { outputFiles } = require("esbuild").buildSync({
  stdin: {
    resolveDir: resolve(renderer),
    contents: `
      export { SchemaSet, SchemaView, buildFormModel, formSchemaIssues } from "./src/domain";
      export { propertyLabel } from "./src/domain/form/labels";
      export { mergeProperties } from "./src/domain/schema/field-walk";
      export { YamlDocumentParser } from "./src/infrastructure/yaml/yaml-parser";
    `,
  },
  bundle: true,
  platform: "node",
  format: "esm",
  banner: {
    js: `import { createRequire } from "node:module";
         const require = createRequire(${JSON.stringify(packagePath)});`,
  },
  write: false,
});
const {
  SchemaSet,
  SchemaView,
  buildFormModel,
  formSchemaIssues,
  propertyLabel,
  mergeProperties,
  YamlDocumentParser,
} = await import(
  "data:text/javascript;base64," + Buffer.from(outputFiles[0].contents).toString("base64")
);

const read = (path) => readFileSync(join(root, path), "utf8");
const config = parse(read("config/kleisis.yml"));
const registry = parse(read(config.paths.registry));
const resources = new Map(Object.entries(registry.resources));
const owned = config.paths.owned_schemas;
const parser = new YamlDocumentParser();

/** Check coverage against the files as well as both export lists. */
function loadSchemas() {
  const documents = new Map();
  const contracts = new Map();
  for (const name of readdirSync(join(root, owned))) {
    if (!name.endsWith(".schema.yml")) continue;
    const path = join(owned, name);
    const schema = parse(read(path));
    assert.equal(resources.get(schema.$id), path, name);
    documents.set(path, schema);
    const contract = schema.properties?._schema?.const;
    if (contract === undefined) continue;
    assert.ok(!contracts.has(contract), `Duplicate contract ${contract}`);
    contracts.set(contract, path);
  }
  const expected = [...contracts.keys()].sort();
  assert.deepEqual([...config.exports].sort(), expected, "Kleisis configuration exports");
  assert.deepEqual([...registry.exports].sort(), expected, "Registry exports");
  assert.deepEqual(registry.schemas, Object.fromEntries(contracts), "Contract paths");
  for (const [id, path] of resources) {
    if (!documents.has(path)) documents.set(path, parse(read(path)));
    assert.equal(documents.get(path).$id, id, path);
  }
  return documents;
}

const published = loadSchemas();

/** Resolve the same registry resources for each independent trial. */
function schemaSet(documents, contract) {
  const path = registry.schemas[contract];
  assert.ok(path, `Missing contract ${contract}`);
  const files = Array.from(documents, ([path, root]) => ({ path, root }));
  return new SchemaSet(path, files, { registryPath: config.paths.registry, documents: resources });
}

/** Visit authored property declarations once, including definitions and union branches. */
function visitProperties(schema, visit) {
  if (!schema || typeof schema !== "object") return;
  for (const [key, field] of Object.entries(schema.properties ?? {})) {
    visit(key, field);
    visitProperties(field, visit);
  }
  for (const keyword of ["$defs", "definitions", "dependentSchemas", "patternProperties"]) {
    for (const child of Object.values(schema[keyword] ?? {})) visitProperties(child, visit);
  }
  for (const keyword of ["allOf", "anyOf", "oneOf", "prefixItems"]) {
    for (const child of schema[keyword] ?? []) visitProperties(child, visit);
  }
  for (const keyword of [
    "items",
    "if",
    "then",
    "else",
    "not",
    "contains",
    "additionalProperties",
  ]) {
    visitProperties(schema[keyword], visit);
  }
}

/** Compare omissions with the intended lowercase wording before removing any local title. */
function trialSchemas() {
  const omitted = structuredClone(published);
  const omissions = [];
  const set = schemaSet(omitted, config.exports[0]);
  for (const [path, schema] of omitted) {
    if (!path.startsWith(owned + "/")) continue;
    visitProperties(schema, (key, field) => {
      const fallback = propertyLabel(key, null);
      if (field.title?.toLowerCase() !== fallback) return;
      const { layers } = set.compose([{ document: path, value: field }]);
      const inherited = layers.slice(1).find(({ keywords }) => "title" in keywords);
      field.title = fallback;
      if (propertyLabel(key, inherited?.keywords.title ?? null) === fallback) {
        omissions.push(field);
      }
    });
  }
  const expected = structuredClone(omitted);
  for (const field of omissions) delete field.title;
  return { expected, omitted, count: omissions.length };
}

/** Keep occurrences distinct when several fields or alternatives reuse one definition. */
function fieldMetadata(set) {
  const fields = new Map();
  function walk(view, path, ancestors) {
    if (ancestors.has(view.identity)) return;
    const parents = new Set(ancestors).add(view.identity);
    const alternatives = view.oneOf();
    const properties = view.properties();
    const groups = alternatives.length
      ? alternatives.map((branch) => mergeProperties(properties, branch.properties()))
      : [properties];
    for (const [index, group] of groups.entries()) {
      const prefix = alternatives.length ? `${path}/oneOf/${index}` : path;
      for (const { key, schema } of group) {
        if (!path && key === "_schema") continue;
        const location = `${prefix}/properties/${key}`;
        assert.ok(!fields.has(location), `Duplicate field occurrence ${location}`);
        fields.set(location, [propertyLabel(key, schema.title), schema.description]);
        walk(schema, location, parents);
      }
    }
    const items = view.items();
    if (items) walk(items, path + "/items", parents);
    const entries = view.dynamicSchema();
    if (entries) walk(entries, path + "/entries", parents);
  }
  walk(SchemaView.root(set), "", new Set());
  return fields;
}

/** Read the labels and guidance of the actual fields, including populated list entries. */
function formFields(set, text) {
  const model = buildFormModel(set, parser.parse(text), text);
  const fields = new Map();
  function walk(field) {
    fields.set(field.id, [field.label, field.description]);
    for (const child of field.children ?? field.items ?? []) walk(child);
  }
  walk(model.root);
  return fields;
}

const { expected, omitted, count } = trialSchemas();

test("omitting redundant titles preserves every contract's labels and guidance", (t) => {
  let occurrences = 0;
  for (const contract of config.exports) {
    const before = schemaSet(expected, contract);
    const after = schemaSet(omitted, contract);
    const fields = fieldMetadata(before);
    assert.ok(fields.size, `No fields visited in ${contract}`);
    assert.deepEqual(fieldMetadata(after), fields, contract);
    assert.deepEqual(
      formSchemaIssues(SchemaView.root(after)),
      formSchemaIssues(SchemaView.root(before)),
      contract,
    );
    occurrences += fields.size;
  }
  assert.ok(count > 0, "No title omissions exercised");
  t.diagnostic(
    `${count} omissions across ${config.exports.length} contracts and ${occurrences} field occurrences`,
  );
});

test("example forms preserve labels and guidance", (t) => {
  const examples = readdirSync(join(root, "examples"), { recursive: true }).filter((name) =>
    name.endsWith(".yml"),
  );
  assert.ok(examples.length);
  for (const name of examples) {
    const text = read(join("examples", name));
    const contract = parse(text)._schema;
    const before = formFields(schemaSet(expected, contract), text);
    assert.deepEqual(formFields(schemaSet(omitted, contract), text), before, name);
  }
  t.diagnostic(`${examples.length} example records`);
});

for (const contract of ["obelos:appraisal@3", "obelos:appraisal@4", "obelos:appraisal@5"]) {
  test(`${contract}: local titles protect appraisal fields from the shared target label`, () => {
  const trial = structuredClone(omitted);
  const properties = trial.get(registry.schemas[contract]).properties;
  for (const key of ["part_of", "source"]) {
    assert.equal(properties[key].title, propertyLabel(key, null));
    delete properties[key].title;
  }
  const set = schemaSet(trial, contract);
  const fields = fieldMetadata(set);
  assert.equal(fields.get("/properties/part_of")[0], "Logical target");
  assert.equal(fields.get("/properties/source")[0], "Logical target");
  assert.ok(formSchemaIssues(SchemaView.root(set)).some(({ path }) => path === "source"));
});
}

// From round@5, the schemas write their titles as lowercase labels.
const lineLabels = { "obelos:round@3": "Line", "obelos:round@4": "Line", "obelos:round@5": "line" };
for (const [contract, lineLabel] of Object.entries(lineLabels)) {
  test(`${contract}: the title of a change overrides the shared line label`, () => {
  const trial = structuredClone(omitted);
  const field = trial.get(registry.schemas[contract]).properties.changes.items.properties.title;
  assert.equal(field.title, "title");
  delete field.title;
  const changes = SchemaView.root(schemaSet(trial, contract))
    .properties()
    .find(({ key }) => key === "changes");
  const title = changes.schema
    .items()
    .properties()
    .find(({ key }) => key === "title");
  assert.equal(title.schema.title, lineLabel);
});
}

const patternLabels = {
  "obelos:round@2": "Reference pattern",
  "obelos:round@3": "Reference pattern",
  "obelos:round@4": "Reference pattern",
  "obelos:round@5": "reference pattern",
};
for (const [contract, patternLabel] of Object.entries(patternLabels)) {
  test(`${contract} distinguishes the four reference patterns when the shared title is omitted`, () => {
    const record = parseAllDocuments(read("tests/records/journal.yml"))
      .map((document) => document.toJSON())
      .find(({ id }) => id === "round.pooling.second");
    record._schema = contract;
    record.documents[0].reference_patterns = parse(
      read("src/obelos/data/report-document/reference-patterns.yml"),
    );
    const text = stringify(record);
    const severities = ["critical", "major", "minor", "none"];
    const before = schemaSet(published, contract);
    const issues = formSchemaIssues(SchemaView.root(before));
    assert.deepEqual(
      issues.map(({ path }) => path),
      severities.slice(1).map((key) => `documents[*].reference_patterns.${key}`),
    );
    for (const { message } of issues) assert.match(message, /reference pattern.*critical/i);

    const trial = structuredClone(published);
    delete trial.get(registry.schemas[contract]).$defs.reference_pattern.title;
    const after = schemaSet(trial, contract);
    assert.deepEqual(formSchemaIssues(SchemaView.root(after)), []);
    const original = formFields(before, text);
    const revised = formFields(after, text);
    for (const key of severities) {
      const path = `documents[0].reference_patterns.${key}`;
      assert.equal(original.get(path)[0], patternLabel);
      assert.equal(revised.get(path)[0], key);
      assert.equal(revised.get(path)[1], original.get(path)[1]);
    }
  });
}
