import pytest

from rnecalc import (
    calcular_escalera,
    calcular_rampa,
    main,
    pendiente_maxima_rampa,
    verificar_escalera,
)


def test_escalera_tipica_vivienda():
    r = calcular_escalera(2.70)
    assert r.contrapasos == 15
    assert r.contrapaso == pytest.approx(0.18)
    assert r.paso == pytest.approx(0.26)
    assert 0.60 <= r.blondel <= 0.64
    assert r.cumple


def test_escalera_requiere_descanso():
    r = calcular_escalera(3.60)
    assert r.contrapasos == 20
    assert r.tramos == 2
    assert r.cumple
    assert any("descanso" in o for o in r.observaciones)


def test_escalera_paso_insuficiente():
    r = calcular_escalera(2.70, paso=0.22)
    assert not r.cumple


def test_verificar_peldano():
    assert verificar_escalera(0.17, 0.28) == []
    assert verificar_escalera(0.19, 0.25)


def test_escalera_altura_invalida():
    with pytest.raises(ValueError):
        calcular_escalera(0)


@pytest.mark.parametrize(
    "desnivel, esperado",
    [(0.20, 12), (0.25, 12), (0.50, 10), (1.00, 8), (1.50, 6), (2.00, 4), (2.50, 2)],
)
def test_tabla_a120(desnivel, esperado):
    assert pendiente_maxima_rampa(desnivel) == esperado


def test_rampa_longitud_minima():
    r = calcular_rampa(0.50)
    assert r.longitud_min == pytest.approx(5.0)


def test_rampa_pendiente_excesiva_y_ancho():
    r = calcular_rampa(1.00, pendiente=10, ancho=0.80)
    assert r.cumple is False
    assert len(r.observaciones) == 2


def test_cli(capsys):
    assert main(["rampa", "0.5", "--pendiente", "8"]) == 0
    assert "CUMPLE" in capsys.readouterr().out
    assert main(["escalera", "2.7"]) == 0
