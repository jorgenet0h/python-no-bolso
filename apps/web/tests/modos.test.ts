import { describe, expect, it } from "vitest";
import { modoInicial } from "../lib/modos";

describe("REQ-046: modos da tela inicial", () => {
  it("sem a flag o app abre direto em Praticar, sem menu", () => {
    expect(modoInicial(false)).toBe("praticar");
  });
  it("com a flag o app abre no menu de modos", () => {
    expect(modoInicial(true)).toBe("menu");
  });
});
