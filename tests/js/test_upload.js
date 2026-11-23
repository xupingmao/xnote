/**
 * 单元测试: _static/js/xnote-ui/x-upload.js 的上传配置
 *
 * 用最小的 xnote / WebUploader / jQuery 桩在 vm 沙箱中加载源码，
 * 验证上传器默认关闭压缩（统一上传原图）。
 *
 * 运行: node tests/js/test_upload.js
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const assert = require("assert");

const SRC = path.join(__dirname, "..", "..", "_static", "js", "xnote-ui", "x-upload.js");

let passed = 0;
let failed = 0;

function check(name, fn) {
    return Promise.resolve()
        .then(fn)
        .then(() => {
            passed++;
            console.log("  PASS: " + name);
        })
        .catch((err) => {
            failed++;
            console.log("  FAIL: " + name + " -> " + err.message);
        });
}

function createEnv() {
    const created = [];
    const xnote = {
        config: { serverHome: "" },
        alert: function () {},
        http: { post: function () {} },
    };
    const $ = function () {
        return {
            length: 0,
            on: function () {},
            is: function () { return false; },
            find: function () { return this; },
        };
    };
    const WebUploader = {
        create: function (options) {
            created.push(options);
            return { on: function () {} };
        },
    };
    const sandbox = {
        xnote: xnote,
        WebUploader: WebUploader,
        $: $,
        console: console,
        setTimeout: setTimeout,
        clearTimeout: clearTimeout,
    };
    sandbox.window = sandbox;
    vm.createContext(sandbox);
    vm.runInContext(fs.readFileSync(SRC, "utf8"), sandbox, { filename: SRC });
    return { sandbox: sandbox, created: created };
}

async function main() {
    console.log("测试 x-upload.js 上传配置");

    await check("默认关闭压缩，上传原图", async () => {
        const env = createEnv();
        env.sandbox.xnote.createUploaderEx({
            fileSelector: "#picker",
            fixOrientation: true,
            fileName: "auto",
        });
        assert.strictEqual(env.created.length, 1);
        assert.strictEqual(env.created[0].compress, null);
    });

    await check("分片上传同样关闭压缩", async () => {
        const env = createEnv();
        env.sandbox.xnote.createUploader({
            fileSelector: "#picker",
            chunked: true,
        });
        assert.strictEqual(env.created.length, 1);
        assert.strictEqual(env.created[0].compress, null);
    });

    console.log("\n结果: " + passed + " passed, " + failed + " failed");
    process.exit(failed === 0 ? 0 : 1);
}

main();
