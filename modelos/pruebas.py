"""Pruebas de las reglas que no pueden fallar (sin servidor ni pytest):
    .venv/bin/python modelos/pruebas.py
"""
import numpy as np
import pandas as pd

import comun as C
from datos_sinteticos import generar as _generar


def generar(n):
    return C.derivar(_generar(n))


def prueba_sin_fuga_en_variables():
    tr = generar(20_000)
    tr, _ = C.universo(tr, 24)
    C.tasas_historicas(tr, [])
    prep = C.Preparador().ajustar(tr)
    assert not C.PROHIBIDAS.intersection(prep.variables), "variable prohibida en el modelo"
    for v in ["retraso_salida", "taxi_out", "taxi_in", "retraso_llegada"]:
        assert v not in prep.transformar(tr).columns


def prueba_guardia_detecta_fuga():
    viejo = list(C.NUMERICAS)
    C.NUMERICAS.append("retraso_salida")
    try:
        C.Preparador().ajustar(pd.DataFrame({c: [1] for c in C.NUMERICAS + C.CATEGORICAS + list(C.CLAVES_TASA)}))
        raise AssertionError("la guardia no detectó retraso_salida")
    except ValueError:
        pass
    finally:
        C.NUMERICAS[:] = viejo


def prueba_tasa_fuera_de_pliegue():
    """La tasa de una fila de entrenamiento no usa su propio año; la de validación usa todo."""
    tr = pd.DataFrame({"origen": ["X"] * 4, "anio": [2010, 2010, 2011, 2011], "y": [1, 1, 0, 0]})
    va = pd.DataFrame({"origen": ["X", "Z"]})
    prior = C.tasas_historicas(tr, [va], {"t": ["origen"]}, m=0.000001)
    assert prior == 0.5
    assert np.allclose(tr.t, [0, 0, 1, 1], atol=1e-4), tr.t.tolist()      # 2010 ve solo 2011 y viceversa
    assert np.isclose(va.t.iloc[0], 0.5) and np.isclose(va.t.iloc[1], 0.5)  # Z sin datos -> prior


def prueba_particion_b():
    df = generar(30_000)
    p = C.particionar(df, "B")
    assert p.entrenamiento.anio.between(2010, 2017).all()
    assert (p.entrenamiento.cubeta < C.POR_MIL_ENTRENAMIENTO).all()
    assert set(p.validacion.datos.anio) == {2018} and set(p.prueba.datos.anio) == {2019}
    assert not p.robustez[0].datos.periodo_covid.any() and p.robustez[1].datos.periodo_covid.all()


def prueba_universo_24_excluye_no_operados():
    d, _ = C.universo(generar(20_000), 24)
    assert not d.cancelado.any() and not d.desviado.any()


def prueba_variantes():
    """La rotación del avión nunca entra a la pregunta 25; la variante operativa agrega sus columnas."""
    assert C.variables_extra("itinerario", 24) == [] and C.variables_extra("congestion", 25) == C.CONGESTION
    try:
        C.variables_extra("operativa", 25)
        raise AssertionError("la rotación del avión entró a la pregunta 25")
    except ValueError:
        pass
    tr, _ = C.universo(generar(20_000), 24)
    C.tasas_historicas(tr, [])
    prep = C.Preparador(extras=C.variables_extra("operativa", 24)).ajustar(tr)
    x = prep.transformar(tr)
    assert "retraso_salida_tramo_anterior" in x and "retraso_salida" not in x
    assert not x[prep.numericas].isna().any().any()
    assert not C.PROHIBIDAS.intersection(prep.variables)


def prueba_unir_clima():
    """El clima se une por aeropuerto y día de salida, sin duplicar ni perder vuelos; lo que falta queda nulo."""
    v = pd.DataFrame({"flight_id": [1, 2, 3], "origen": ["AAA", "BBB", "AAA"], "destino": ["BBB", "ZZZ", "BBB"],
                      "fecha_id": [20190101, 20190101, 20190102]})
    cl = pd.DataFrame({"iata": ["AAA", "BBB", "AAA"], "fecha_id": [20190101, 20190101, 20190103],
                       **{c: [1.0, 2.0, 9.0] for c in C.CLIMA_BASE}})
    u = C.unir_clima(v, cl)
    assert u.flight_id.tolist() == [1, 2, 3]
    assert u.lluvia_mm_origen.tolist()[:2] == [1.0, 2.0] and np.isnan(u.lluvia_mm_origen.iloc[2])
    assert u.lluvia_mm_destino.iloc[0] == 2.0 and u.lluvia_mm_destino.iloc[1:].isna().all()
    assert set(C.CLIMA) <= set(u.columns)
    assert C.variables_extra("clima", 25) == C.CLIMA
    try:
        C.variables_extra("operativa_clima", 25)
        raise AssertionError("la rotación del avión entró a la pregunta 25")
    except ValueError:
        pass
    try:                                    # dos filas del mismo aeropuerto y día duplicarían vuelos
        C.unir_clima(v, pd.concat([cl, cl.iloc[[0]]]))
        raise AssertionError("no detectó clima duplicado")
    except pd.errors.MergeError:
        pass


def prueba_elegir_estacion_clima():
    """Se toma la primera estación candidata con datos suficientes; si ninguna llega, la de mayor cobertura."""
    import descargar_clima as D
    c = [("a", "A", 1.0, True), ("b", "B", 2.0, True), ("c", "C", 3.0, False)]
    assert D.elegir(c, {"a": 0.1, "b": 0.9, "c": 1.0}.get) == (c[1], 0.9)
    assert D.elegir(c, {"a": 0.1, "b": 0.5, "c": 0.2}.get) == (c[1], 0.5)
    assert D.elegir(c, {"a": 0.0, "b": 0.0, "c": 0.0}.get) == (None, 0.0)
    cerca = pd.DataFrame({"id": ["x", "y"], "nombre": ["X", "Y"], "lat": [10.0, 10.05], "lon": [20.0, 20.0]})
    lejos = pd.DataFrame({"id": ["x", "z", "w"], "nombre": ["X", "Z", "W"], "lat": [10.0, 10.3, 12.0],
                          "lon": [20.0, 20.0, 20.0]})
    orden = D.candidatas(10.0, 20.0, cerca, lejos)
    assert [o[0] for o in orden] == ["x", "y", "z"]        # w queda a más de KM_MAXIMA; x no se repite
    assert [o[3] for o in orden] == [True, True, False]
    crudo = pd.DataFrame({"DATE": ["2019-01-02"], "PRCP": ["3.6"], "WT03": ["    1"]})
    n = D.normalizar(crudo).iloc[0]
    assert n.fecha_id == 20190102 and np.isclose(n.lluvia_mm, 3.6) and n.tormenta == 1 and n.niebla == 0
    assert np.isnan(n.viento_medio_ms)


def prueba_deciles():
    y = np.array([1] * 10 + [0] * 90)
    t = C.tabla_deciles(y, np.linspace(1, 0, 100))          # puntaje perfecto
    assert len(t) == 10 and t.filas.eq(10).all()
    assert t.tasa_pct.iloc[0] == 100 and t.tasa_pct.iloc[1:].eq(0).all()
    assert np.isclose(t.veces_el_promedio.iloc[0], 10) and t.pct_positivos_acumulado.iloc[-1] == 100


def prueba_metricas():
    m = C.metricas([1, 0, 1, 0], [0.9, 0.8, 0.2, 0.1], 0.5)
    assert (m["vp"], m["fp"], m["fn"], m["vn"]) == (1, 1, 1, 1)
    assert m["precision"] == 0.5 and m["recall"] == 0.5
    sin = C.metricas([1, 0, 0, 0], [0.25] * 4, float("inf"))
    assert sin["recall"] == 0 and sin["accuracy"] == 0.75


def prueba_umbral_para_recall():
    rng = np.random.default_rng(1)
    y = (rng.random(5000) < 0.1).astype(int)
    p = np.clip(0.3 * y + rng.random(5000) * 0.7, 0, 1)
    u20, u50 = C.umbral_para_recall(y, p, 0.20), C.umbral_para_recall(y, p, 0.50)
    assert C.metricas(y, p, u20)["recall"] >= 0.20 and C.metricas(y, p, u50)["recall"] >= 0.50
    assert u50 <= u20                                    # más recall exige un umbral más bajo
    assert C.umbral_para_recall(y, p, 1.0) <= p[y == 1].min()
    tab = C.tabla_umbrales(y, p, y, p, objetivos=(0.2, 0.5))
    assert list(tab.criterio)[0].startswith("máximo F1") and len(tab) == 3
    assert (tab.recall_prueba.iloc[1:] >= [0.2, 0.5]).all()
    assert (tab.alertas_prueba == tab.vp_prueba + tab.fp_prueba).all()


def prueba_manifiesto_clima():
    import tempfile
    from pathlib import Path

    import manifiesto_clima as M
    with tempfile.TemporaryDirectory() as d:
        cache = Path(d)
        (cache / "estaciones").mkdir()
        (cache / "ghcnd-stations.txt").write_text("catalogo")
        (cache / "estaciones" / "USW00000001.csv").write_text("DATE,PRCP\n2010-01-01,0\n")
        (cache / "estaciones" / "USW00000002.csv").write_text("")          # candidata sin datos
        mapa = pd.DataFrame({"iata_code": ["AAA", "BBB", "CCC"],
                             "estacion_id": ["USW00000001", "USW00000001", None]})
        man = M.construir(cache, mapa)
        assert list(man.columns) == M.COLUMNAS and len(man) == 3
        fila = man.set_index("archivo").loc["estaciones/USW00000001.csv"]
        assert fila.aeropuertos == "AAA BBB" and fila.bytes == 23 and fila.url.startswith("https://www.ncei")
        assert man.set_index("archivo").loc["estaciones/USW00000002.csv"].aeropuertos == ""
        assert man.set_index("archivo").loc["ghcnd-stations.txt"].url.endswith("/ghcn/daily/ghcnd-stations.txt")
        assert (M.verificar(cache, man).estado == "OK").all()
        (cache / "estaciones" / "USW00000001.csv").write_text("DATE,PRCP\n2010-01-01,9\n")
        (cache / "ghcnd-stations.txt").unlink()
        estados = M.verificar(cache, man).set_index("archivo").estado
        assert estados["estaciones/USW00000001.csv"] == "DISTINTO"
        assert estados["ghcnd-stations.txt"] == "FALTA"
        assert estados["estaciones/USW00000002.csv"] == "OK"


if __name__ == "__main__":
    for nombre, f in list(globals().items()):
        if nombre.startswith("prueba_"):
            f()
            print("OK", nombre)
