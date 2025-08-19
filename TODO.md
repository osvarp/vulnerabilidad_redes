# TODO List

> **Based on**: Oscar's email feedback and code review  
> **Priority**: ASAP tasks for project completion (Mateo's given priority)

## 🔴 CRITICAL PRIORITY

### 1. Fix Model._set_constants() Architecture Issue

**File**: `src/vuln.py` (lines 444-461)  
**Problem**: Bad practice - setting constants directly on imported modules as global variables  
**Impact**: Thread-safety issues, non-reusable in concurrent environments  
**Oscar's note**: "Algo me dice que eso tiene malas practicas"

**May be is this (?) 🤔**:

```python
def _set_constants(self) -> None:
    import model.networkCost_model
    model.networkCost_model.toneladaPorCamion = self._toneladaPorcamion
    model.networkCost_model.costoPorToneladaPorKm = self._costoPorToneladaPorKm
    # ... more global assignments
```

**Action Items**:

- [X] Fix python 'types'
- [X] Pass constants as parameters instead of global assignments
- [X] Refactor to use configuration object pattern
      SOLUTION: I don't think it is necessary. 
- [X] Update affected modules: `model/networkCost_model.py`, `model/functionsAndFormulas.py`
- [ ] Test thread safety with multiple Model instances

---

## 🟡 HIGH PRIORITY

### 2. Implement Threading for Parallelization

**File**: `src/model/networkIndex_model.py`  
**Problem**: Multiprocessing overhead makes code slower than sequential  
**Oscar's note**: "con procesos parece que el overhead de crear nuevos procesos hace que sea antes mas lento que antes"

**Action Items**:

- [ ] Implement threading alternative to `multiprocessing.Pool()`
- [ ] Create benchmark tests comparing threading vs multiprocessing vs sequential
- [ ] Update `calc_scenarios_cost_paral` class implementation
- [ ] Add configuration option to choose parallelization method

### 3. Create Unified Command-Line Interface

**Problem**: Visualization functions exist but aren't connected to main interface  
**Oscar's note**: "no hay una interfaz para mostrar los resultados en terminal, excel o pyvis"

**Available functions** (in `src/utils/visualization.py`):

- `stdoutOutput()` - Terminal output
- `excelDatOutput()` - Excel export  
- `displayPyvis()` - Interactive network visualization

**Action Items**:

- [ ] Create main CLI script (`main.py` or `cli.py`)
- [ ] Add argument parsing for output format selection
- [ ] Connect visualization methods to main API
- [ ] Add command-line help and documentation
- [ ] Test all output formats

### 4. Complete Package Setup

**File**: `pyproject.toml`  
**Problem**: Incomplete package configuration, missing dependencies

**Action Items**:

- [ ] Add all required dependencies from README.md:
  - [ ] `pyvis` (network visualization)
  - [ ] `openpyxl` (Excel reading)
  - [ ] `xlsxwriter` (Excel writing)
  - [ ] `scipy` (numerical methods)
  - [ ] `matplotlib` (plotting)
  - [ ] `numpy` (if needed)
- [ ] Add proper project metadata
- [ ] Set up entry points for CLI
- [ ] Add development dependencies
- [ ] Test package installation

---

## 🟢 MEDIUM PRIORITY

### 5. Testing and Validation

**Problem**: Main API hasn't been tested  
**Oscar's note**: "No he probado nada de lo que esta en vuln.py"

**Action Items**:

- [ ] Create integration tests for `src/vuln.py`
- [ ] Add performance tests for parallel vs sequential processing
- [ ] Test `Model` and `Data` classes thoroughly
- [ ] Validate all cost calculation methods
- [ ] Add regression tests

### 6. Generate Documentation

**Problem**: No automated documentation system  
**Oscar's note**: "hacer lo de generar la documentación"

**Action Items**:

- [ ] Set up Sphinx documentation
- [ ] Generate API documentation from docstrings
- [ ] Create user guide and tutorials
- [ ] Add examples and use cases
- [ ] Document visualization options
- [ ] Set up automated documentation builds

### 7. Code Quality Improvements

#### Consolidate Excel Libraries

**File**: `src/utils/visualization.py`  
**Problem**: Using both `xlsxwriter` and `openpyxl`

**Action Items**:

- [ ] Choose one Excel library (recommend `openpyxl` for read/write)
- [ ] Refactor all Excel-related functions
- [ ] Update dependencies in `pyproject.toml`

#### Fix Duplicate Code

**Files**: `src/vuln.py`  
**Problem**: `_node_assert` and `_edge_assert` duplicated between `Data` and `Model`

**Action Items**:

- [ ] Create shared utility module or base class
- [ ] Remove duplicate assertion methods
- [ ] Ensure consistent error handling

### 8. Internationalization

**Files**: `src/vuln.py` (lines ~350-360)  
**Problem**: Spanish variable names in English codebase

**Action Items**:

- [ ] Translate Spanish constants to English:
  - [ ] `toneladaPorcamion` → `tons_per_truck`
  - [ ] `costoPorToneladaPorKm` → `cost_per_ton_per_km`
  - [ ] `personaPorCamion` → `persons_per_truck`
  - [ ] `equivalenciaCamionAuto` → `truck_car_equivalence`
- [ ] Update all references in codebase
- [ ] Update documentation

---

## 🟢 LOW PRIORITY

### 9. Architecture Decisions

**Problem**: Uncertainty about data attribute visibility  
**Oscar's note**: "Tengo serias dudas sobre dejar los atributos de vuln.Data como publicos"

**Action Items**:

- [ ] Design proper encapsulation strategy
- [ ] Consider property decorators for controlled access
- [ ] Document access patterns
- [ ] Ensure backward compatibility

### 10. Code Organization

**Files**: Various in `deprecated_stuff/`  
**Problem**: Unused code taking up space

**Action Items**:

- [ ] Review deprecated code for useful components
- [ ] Clean up or properly archive deprecated modules
- [ ] Update project structure documentation

---

## 🚀 RECOMMENDED IMPLEMENTATION ORDER

1. **Start with #1** (Fix `_set_constants()`) - Fundamental architectural fix
2. **Then #3** (CLI interface) - Makes tool immediately usable  
3. **Then #4** (Package setup) - Enables distribution
4. **Then #2** (Threading) - Performance improvements
5. **Parallel work**: #5 (Testing) throughout development

---

## 📝 NOTES

- Oscar will focus on `/plot` directory for graphics generation
- Oscar won't be making major changes elsewhere, so these tasks are ready for implementation
- Priority should be on making the tool usable and distributable first
- Performance optimizations can come after basic functionality is solid

---
