import test from "node:test";
import assert from "node:assert/strict";

import {
  ALFABETO_SENHA,
  SENHA_MINIMA,
  gerarSenhaProvisoria,
  mensagemDoErro,
} from "../features/edutrilha/senha-provisoria";

test("senha gerada: 10 caracteres, só o alfabeto, com letra e dígito", () => {
  for (let i = 0; i < 1000; i++) {
    const senha = gerarSenhaProvisoria();
    assert.equal(senha.length, 10);
    for (const c of senha) assert.ok(ALFABETO_SENHA.includes(c), `caractere fora do alfabeto: ${c}`);
    assert.match(senha, /[a-zA-Z]/);
    assert.match(senha, /[0-9]/);
  }
});

test("alfabeto sem caracteres que se confundem", () => {
  for (const c of "0Oo1lIi") assert.ok(!ALFABETO_SENHA.includes(c), c);
});

test("nunca gera abaixo do mínimo do backend", () => {
  assert.equal(gerarSenhaProvisoria(4).length, SENHA_MINIMA);
});

test("mensagens de erro em português", () => {
  assert.equal(
    mensagemDoErro([{ msg: "Value error, Password must be at least 8 characters" }]),
    "A senha precisa ter pelo menos 8 caracteres.",
  );
  assert.equal(
    mensagemDoErro("Esta conta troca a senha no EduTrilha."),
    "Esta conta troca a senha no EduTrilha.",
  );
  assert.equal(mensagemDoErro("User not found"), "Conta não encontrada. Atualize a lista.");
  assert.equal(
    mensagemDoErro("Password changes are only available for local authenticated accounts."),
    "A troca de senha não está disponível neste ambiente.",
  );
  assert.equal(mensagemDoErro(undefined), "Não foi possível redefinir a senha. Tente de novo.");
  assert.equal(mensagemDoErro("boom"), "Não foi possível redefinir a senha. Tente de novo.");
});
