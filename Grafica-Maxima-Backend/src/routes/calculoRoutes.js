const express = require("express");
const router = express.Router();
const { apenasAdmin } = require("../middlewares/AuthRole");
const metroQuadradoController = require("../controllers/MetroQuadradoController");

router.get("/tipos", metroQuadradoController.listarTipos);
router.post("/metro-quadrado/simulacao", metroQuadradoController.simular);
router.post("/metro-quadrado", metroQuadradoController.calcular);

router.put("/tipos/atualizar", apenasAdmin, metroQuadradoController.atualizarPreco);

module.exports = router;
