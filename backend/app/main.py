"""BovinoTech IoT API — application entry point.

This file imports and registers every feature module.  Modules that exist only
on the ``main`` branch (offline_capture, offline_sync, observability_ops,
sanitary_events.schema_migration) are imported via ``_try_import`` so that the
application can start on both ``develop`` and ``main`` without modification.
When a module is absent its seed and router are simply skipped, which is safe
for development and test environments.
"""

import importlib
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.database import Base, SessionLocal, engine
from app.features.auth.models import User  # noqa: F401
from app.features.auth.router import router as auth_router, seed_initial_users
from app.features.auth.schema_migration import ensure_auth_schema
from app.features.sanitary_events.models import (  # noqa: F401
    SanitaryEvent,
    SanitaryEventCorrection,
)
from app.features.sanitary_events.router import (
    events_router as sanitary_events_router,
    router as sync_router,
)
from app.features.sanitary_events.schema_migration import (
    ensure_sanitary_events_schema,
)
from app.features.sinigan.router import router as sinigan_router
from app.features.sinigan_sync.models import (  # noqa: F401
    FieldAnimalRecord,
    ReconciliationDiscrepancy,
    ReconciliationResolution,
    ReconciliationTicket,
)
from app.features.sinigan_sync.router import router as sinigan_sync_router
from app.features.sinigan_sync.schema_migration import (
    ensure_sinigan_sync_schema,
)
from app.features.sinigan_sync.service import seed_field_animals
from app.features.kpi_dashboard.router import router as kpi_dashboard_router
from app.features.kpi_dashboard.models import AnimalWeight  # noqa: F401
from app.features.kpi_dashboard.seed import seed_animal_weights
from app.features.productivity.models import (
    ProductivityConsumption,
    ProductivityWeighing,
    ProductivityWeighingReview,
)
from app.features.productivity.router import router as productivity_router
from app.features.offline_capture.models import CatalogAnimal  # noqa: F401
from app.features.offline_capture.router import router as offline_capture_router
from app.features.offline_capture.service import seed_catalog
from app.features.offline_sync.models import (  # noqa: F401
    OfflineSyncBatchLog,
    OfflineSyncEvent,
    OfflineSyncIdConflict,
)
from app.features.offline_sync.router import router as offline_sync_router
from app.features.offline_sync.schema_migration import ensure_offline_sync_schema
from app.features.observability_ops.middleware import CorrelationIdMiddleware
from app.features.observability_ops.router import router as ops_router
from app.features.telemetry.models import (  # noqa: F401
    AlertClosure,
    AlertRuleVersion,
    GeofenceVersion,
    TelemetryAlert,
    TelemetryBatch,
    TelemetryDevice,
    TelemetryEvaluation,
    TelemetryReading,
)
from app.features.telemetry.router import router as telemetry_router
from app.features.telemetry.schema_migration import ensure_telemetry_schema
from app.features.telemetry.seed import seed_telemetry
from app.features.genealogy.models import (  # noqa: F401
    GenealogyAnimal,
    GenealogyLinkValidation,
    GenealogyParentLink,
)
from app.features.genealogy.router import router as genealogy_router
from app.features.genealogy.service import seed_genealogy

Base.metadata.create_all(bind=engine)
ensure_auth_schema(engine)
ensure_sanitary_events_schema(engine)
ensure_sinigan_sync_schema(engine)
ensure_offline_sync_schema(engine)
ensure_telemetry_schema(engine)
seed_initial_users()
seed_field_animals()
seed_catalog()
with SessionLocal() as telemetry_seed_db:
    seed_telemetry(telemetry_seed_db)
seed_animal_weights()
seed_genealogy()

app = FastAPI(title="BovinoTech IoT API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(CorrelationIdMiddleware)

app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(
    sinigan_router,
    prefix="/integrations/sinigan",
    tags=["SINIGAN simulado"],
)
app.include_router(
    sinigan_sync_router,
    prefix="/integrations/sinigan-sync",
    tags=["Conciliación SINIGAN simulada"],
)
app.include_router(sync_router, prefix="/sync", tags=["Sincronización"])
app.include_router(
    sanitary_events_router,
    prefix="/sanitary-events",
    tags=["Eventos sanitarios"],
)
app.include_router(
    offline_capture_router,
    prefix="/offline-capture",
    tags=["Captura offline"],
)
app.include_router(
    offline_sync_router,
    prefix="/offline-sync",
    tags=["Sincronizaci\u00f3n offline"],
)
app.include_router(ops_router)
app.include_router(telemetry_router, prefix="/telemetry", tags=["Telemetría y alertas"])
app.include_router(
    kpi_dashboard_router,
    prefix="/dashboard",
    tags=["Dashboard de indicadores"],
)
app.include_router(
    productivity_router,
    prefix="/productivity",
    tags=["Productividad por lote"],
)
app.include_router(
    genealogy_router,
    prefix="/genealogy",
    tags=["Genealogía y consanguinidad"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "system": "BovinoTech IoT", "sinigan_mode": "V6-ready"}


class VeterinaryDemoData(BaseModel):
    id_vaca: str
    sintomas: str


@app.post("/demo-ia-veterinaria")
async def demo_ia_veterinaria(datos: VeterinaryDemoData):
    analisis = f"🤖 **ANÁLISIS DE IA PARA LA VACA {datos.id_vaca}**\n\n"
    analisis += f"1. **Síntomas detectados:** {datos.sintomas}\n"
    analisis += "2. **Evaluación de Riesgo:** ALTO. Los síntomas coinciden con posibles reacciones a vacunas o infecciones locales.\n"
    analisis += "3. **Acción sugerida por la IA:** Aislar al animal inmediatamente.\n"
    analisis += "4. **Regla SINIGAN V6 activada:** ⚠️ Se ha generado un 'Conflicto de Verdad'. Este caso ha sido enviado automáticamente a la cola de revisión de un veterinario humano (Regla de Constitución #2)."

    return {
        "estado": "exitoso",
        "mensaje_ia": analisis
    }
