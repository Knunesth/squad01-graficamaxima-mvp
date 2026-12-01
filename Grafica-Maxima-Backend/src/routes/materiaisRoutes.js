const router = require("express").Router();
const db = require("../config/db");
const { autenticar, apenasAdmin } = require("../middlewares/AuthRole");
const { texto, numero, id, HttpError } = require("../utils/validation");

function nomeCategoria(valor) {
  const nome = typeof valor === "string" ? valor.trim() : "";
  if (nome.length < 2 || nome.length > 50)
    throw new HttpError(422, "Categoria inválida.");
  return nome;
}

function dados(body) {
  // Além das categorias padrão, o administrador pode criar categorias novas.
  const categoria = nomeCategoria(body.categoria);
  return [
    categoria,
    texto(body.nome, "Subcategoria", 100, true),
    ...["custo_fixo", "custo_unitario", "lucro_fixo", "lucro_unitario"].map(
      (key) => numero(body[key] ?? 0, key),
    ),
  ];
}

// Garante que a categoria usada por um material exista na lista de categorias.
const registrarCategoria = (categoria) =>
  db.query(
    "INSERT INTO categoria_material (nome) VALUES ($1) ON CONFLICT (nome) DO NOTHING",
    [categoria],
  );

router.get("/", autenticar, async (req, res) => {
  const { rows: itens } = await db.query(
    "SELECT * FROM material WHERE ativo = true ORDER BY categoria, nome",
  );
  const { rows: categorias } = await db.query(
    "SELECT nome FROM categoria_material ORDER BY id_categoria",
  );
  res.json({
    categorias: [
      ...new Set([...categorias.map((c) => c.nome), ...itens.map((item) => item.categoria)]),
    ],
    itens,
  });
});

router.post("/", [autenticar, apenasAdmin], async (req, res) => {
  const valores = dados(req.body);
  await registrarCategoria(valores[0]);
  const { rows } = await db.query(
    "INSERT INTO material (categoria, nome, custo_fixo, custo_unitario, lucro_fixo, lucro_unitario) VALUES ($1, $2, $3, $4, $5, $6) RETURNING id_material",
    valores,
  );
  res.status(201).json({ id_material: rows[0].id_material });
});

// Renomeia uma categoria e move os materiais dela para o novo nome.
router.put("/categorias/:nome", [autenticar, apenasAdmin], async (req, res) => {
  const atual = nomeCategoria(req.params.nome);
  const novo = nomeCategoria(req.body.nome);
  const conn = await db.getClient();
  try {
    await conn.beginTransaction();
    const { rowCount: existe } = await conn.query(
      "SELECT 1 FROM categoria_material WHERE nome = $1 FOR UPDATE",
      [atual],
    );
    const { rowCount: comMateriais } = await conn.query(
      "SELECT 1 FROM material WHERE categoria = $1 LIMIT 1",
      [atual],
    );
    if (!existe && !comMateriais) throw new HttpError(404, "Categoria não encontrada.");
    if (novo !== atual) {
      const { rowCount: repetida } = await conn.query(
        "SELECT 1 FROM categoria_material WHERE nome = $1",
        [novo],
      );
      if (repetida) throw new HttpError(409, "Já existe uma categoria com esse nome.");
      if (existe)
        await conn.query("UPDATE categoria_material SET nome = $1 WHERE nome = $2", [novo, atual]);
      else
        await conn.query("INSERT INTO categoria_material (nome) VALUES ($1)", [novo]);
      await conn.query("UPDATE material SET categoria = $1 WHERE categoria = $2", [novo, atual]);
    }
    await conn.commit();
    res.json({ message: "Categoria atualizada.", nome: novo });
  } catch (error) {
    await conn.rollback();
    throw error;
  } finally {
    conn.release();
  }
});

// Só exclui categoria sem materiais ativos, para ninguém perder material sem querer.
router.delete("/categorias/:nome", [autenticar, apenasAdmin], async (req, res) => {
  const nome = nomeCategoria(req.params.nome);
  const conn = await db.getClient();
  try {
    await conn.beginTransaction();
    const { rowCount: existe } = await conn.query(
      "SELECT 1 FROM categoria_material WHERE nome = $1 FOR UPDATE",
      [nome],
    );
    if (!existe) throw new HttpError(404, "Categoria não encontrada.");
    const { rows } = await conn.query(
      "SELECT COUNT(*)::int AS total FROM material WHERE categoria = $1 AND ativo = true",
      [nome],
    );
    if (rows[0].total)
      throw new HttpError(
        409,
        "Esta categoria ainda tem materiais. Remova ou mova os materiais antes de excluí-la.",
      );
    await conn.query("DELETE FROM categoria_material WHERE nome = $1", [nome]);
    await conn.commit();
    res.json({ message: "Categoria excluída." });
  } catch (error) {
    await conn.rollback();
    throw error;
  } finally {
    conn.release();
  }
});

router.put("/:id", [autenticar, apenasAdmin], async (req, res) => {
  const valores = dados(req.body);
  await registrarCategoria(valores[0]);
  const { rowCount } = await db.query(
    "UPDATE material SET categoria = $1, nome = $2, custo_fixo = $3, custo_unitario = $4, lucro_fixo = $5, lucro_unitario = $6 WHERE id_material = $7 AND ativo = true",
    [...valores, id(req.params.id)],
  );
  if (!rowCount)
    throw new HttpError(404, "Material não encontrado.");
  res.json({ message: "Material atualizado." });
});

router.delete("/:id", [autenticar, apenasAdmin], async (req, res) => {
  const { rowCount } = await db.query(
    "UPDATE material SET ativo = false WHERE id_material = $1 AND ativo = true",
    [id(req.params.id)],
  );
  if (!rowCount)
    throw new HttpError(404, "Material não encontrado.");
  res.json({
    message:
      "Material removido do catálogo. Orçamentos anteriores foram preservados.",
  });
});

module.exports = router;
