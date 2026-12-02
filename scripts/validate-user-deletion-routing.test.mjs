import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const chart = "helm-charts/api-gateway";
const routes = [
  ["aiTutorBaseUrl", "PLAYSAY_AI_TUTOR_SERVICE_BASE_URL", "ai-tutor"],
  ["vocabularyBaseUrl", "PLAYSAY_VOCABULARY_SERVICE_BASE_URL", "vocabulary"],
  ["keyboardBaseUrl", "PLAYSAY_KEYBOARD_SERVICE_BASE_URL", "keyboard"],
];

test("the release routing gate checks the effective API Deployment in both environments", () => {
  const fixture = mkdtempSync(join(tmpdir(), "api-deletion-routing-"));
  const copy = path => {
    mkdirSync(dirname(join(fixture, path)), { recursive: true });
    cpSync(join(root, path), join(fixture, path), { recursive: true });
  };
  const run = () => spawnSync("sh", ["scripts/validate-regional-routing-release.sh", fixture, "WORKTREE", "HEAD"],
    { cwd: fixture, encoding: "utf8" });
  const rejects = (environment, service) => {
    const result = run();
    assert.equal(result.status, 1, result.stderr);
    assert.ok(result.stderr.includes(`${environment}: invalid deletion route for ${service}-service`), result.stderr);
  };
  try {
    copy(chart);
    for (const env of ["dev", "prod"]) copy(`argocd-apps/${env}/apps/api-gateway.yaml`);
    copy("scripts/validate-user-deletion-routing.sh");
    copy("scripts/validate-regional-routing-release.sh");

    // The regional gate also reads a platform source and a Git baseline. Its own suite covers those.
    const config = join(fixture, "backend/api-gateway/src/main/resources/application.yaml");
    const binding = join(fixture, "backend/api-gateway/src/test/kotlin/com/playsay/gateway/service/RegionalMediaRoutingBindingTest.kt");
    mkdirSync(dirname(config), { recursive: true });
    mkdirSync(dirname(binding), { recursive: true });
    writeFileSync(config, 'signaling-mode: ${PLAYSAY_REGIONAL_SIGNALING_MODE:}\nmedia-mode: ${PLAYSAY_REGIONAL_MEDIA_MODE:}\n');
    writeFileSync(binding, "");
    for (const args of [["init", "-q"], ["add", "."], ["-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture"]]) {
      assert.equal(spawnSync("git", args, { cwd: fixture }).status, 0);
    }
    const baseline = run();
    assert.equal(baseline.status, 0, baseline.stderr);

    const prod = join(fixture, chart, "values-prod.yaml");
    const deploy = join(fixture, chart, "templates/deployment.yaml");
    const values = readFileSync(prod, "utf8");
    const template = readFileSync(deploy, "utf8");
    for (const [key, field, service] of routes) {
      const line = `  ${key}: http://${service}-service.playsay-prod.svc.cluster.local\n`;
      assert.ok(values.includes(line));
      writeFileSync(prod, values.replace(line, ""));
      rejects("prod", service);
      const other = service === "keyboard" ? "vocabulary" : "keyboard";
      writeFileSync(prod, values.replace(line, line.replace(`${service}-service.`, `${other}-service.`)));
      rejects("prod", service);
      writeFileSync(prod, values);

      const entry = `            - name: ${field}\n              value: {{ .Values.userData.${key} | quote }}\n`;
      assert.ok(template.includes(entry));
      for (const replacement of ["", entry + entry]) {
        writeFileSync(deploy, template.replace(entry, replacement));
        rejects("dev", service);
      }
      writeFileSync(deploy, template);
    }
  } finally {
    rmSync(fixture, { recursive: true, force: true });
  }
});
