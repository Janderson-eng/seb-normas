// Execute no console do navegador (F12) com a página aberta e carregada:
// https://www.ons.org.br/paginas/sobre-o-ons/procedimentos-de-rede/vigentes
// Copia para a área de transferência a revisão mais recente de cada submódulo,
// no formato: codigo|titulo|tipo|revisao|vigencia|arquivo
(() => {
  const itens = [...document.querySelectorAll("div.item.arquivo")].map(d => {
    const t = d.innerText.replace(/\s+/g, " ").trim();
    const a = d.querySelector('a[href*="retornarpdf"]');
    const m = t.match(/^(.*?) Tipo de documento: (.*?) \| Revisão: ([\d.]+)(?: \| Vigência: ([\d\/]+))?/);
    if (!m || !a) return null;
    const arquivo = decodeURIComponent(a.href.split("ecmpdf/")[1] || "");
    const chave = arquivo.replace(/_[\d.]+.*$/, "").replace("Súbmodulo", "Submódulo");
    return { titulo: m[1].replace(/^[\d.]+ - /, ""), tipo: m[2], rev: m[3], vig: m[4] || "", arquivo, chave };
  }).filter(Boolean);
  const melhor = {};
  for (const i of itens) if (!melhor[i.chave] || i.rev > melhor[i.chave].rev) melhor[i.chave] = i;
  const linhas = Object.values(melhor)
    .sort((a, b) => a.chave.localeCompare(b.chave, undefined, { numeric: true }))
    .map(o => [o.chave.replace("Submódulo ", ""), o.titulo, o.tipo, o.rev, o.vig, o.arquivo].join("|"));
  copy(linhas.join("\n"));
  console.log(`${linhas.length} submódulos copiados para a área de transferência.`);
})();
