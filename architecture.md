# Sheduller Application Architecture

## Overview
The Sheduller application is a scheduling system designed to create balanced schedules for teachers, taking into account their availability constraints. The current implementation is a monolithic script that handles Excel file processing, schedule generation, and output formatting.

## Current Implementation Analysis
The existing `voscreska.py` script contains all functionality in a single file:
- Reading teacher data from Excel
- Generating schedule dates
- Creating balanced schedules with availability constraints
- Writing formatted output to Excel with color coding
- Special case handling for specific dates

### Limitations of Current Implementation
1. **Tight Coupling**: All functionality is in a single file, making maintenance difficult
2. **Limited Extensibility**: Adding new features requires modifying core logic
3. **No Separation of Concerns**: Data processing, business logic, and presentation are mixed
4. **Hard-coded Values**: Date ranges and special cases are hard-coded
5. **Limited Testability**: Difficult to unit test individual components

## Proposed Architecture

### 1. Layered Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                       │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐   │
│  │   CLI/UI    │  │   Excel IO   │  │  Formatters      │   │
│  └─────────────┘  └─────────────┘  └──────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                     Business Logic Layer                    │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐       │
│  │ Scheduler   │  │ Validator  │  │  Constraints    │       │
│  └─────────────┘  └─────────────┘  └──────────────────┘       │
├─────────────────────────────────────────────────────────────┤
│                      Data Access Layer                      │
│  ┌─────────────┐  ┌─────────────┐                           │
│  │ Data Model │  │  Storage   │                           │
│  └─────────────┘  └─────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

### 2. Component Design

#### 2.1 Data Model Layer
**Purpose**: Define data structures and interfaces for application data

**Components**:
- `Teacher`: Represents a teacher with name and availability constraints
- `Schedule`: Represents a complete schedule with teacher assignments
- `DateConstraint`: Represents date availability constraints
- `ScheduleEntry`: Represents a single teacher assignment for a date

#### 2.2 Data Access Layer
**Purpose**: Handle data persistence and retrieval

**Components**:
- `ExcelDataReader`: Reads teacher data and constraints from Excel
- `ExcelDataWriter`: Writes formatted schedules to Excel with styling
- `DataValidator`: Validates data integrity and constraints

#### 2.3 Business Logic Layer
**Purpose**: Implement core scheduling algorithms and business rules

**Components**:
- `ScheduleGenerator`: Core algorithm for creating balanced schedules
- `ConstraintChecker`: Validates teacher availability for specific dates
- `ScheduleOptimizer`: Optimizes schedule distribution for fairness
- `SpecialCaseHandler`: Handles specific date requirements

#### 2.4 Presentation Layer
**Purpose**: Handle user interaction and output formatting

**Components**:
- `CommandLineInterface`: Command-line interface for user interaction
- `ExcelFormatter`: Applies formatting and styling to Excel output
- `ReportGenerator`: Creates summary reports and statistics

### 3. Module Structure
```
sheduller/
├── __init__.py
├── main.py                 # Application entry point
├── models/                  # Data models
│   ├── __init__.py
│   ├── teacher.py          # Teacher data model
│   ├── schedule.py         # Schedule data model
│   └── constraints.py     # Constraint data models
├── data/                   # Data access layer
│   ├── __init__.py
│   ├── excel_reader.py     # Excel data reader
│   ├── excel_writer.py     # Excel data writer
│   └── validator.py        # Data validator
├── core/                   # Business logic
│   ├── __init__.py
│   ├── scheduler.py         # Schedule generation
│   ├── constraint_checker.py # Constraint validation
│   └── optimizer.py        # Schedule optimization
├── presentation/            # Presentation layer
│   ├── __init__.py
│   ├── cli.py             # Command-line interface
│   ├── formatter.py        # Output formatting
│   └── reports.py        # Report generation
├── config/                 # Configuration
│   ├── __init__.py
│   └── settings.py        # Application settings
├── utils/                 # Utility functions
│   ├── __init__.py
│   └── helpers.py        # Helper functions
└── tests/                 # Test suite
    ├── __init__.py
    ├── test_models.py
    ├── test_data.py
    ├── test_core.py
    └── test_presentation.py
```

### 4. Key Design Patterns

#### 4.1 Strategy Pattern
Used for different scheduling algorithms:
```python
class SchedulingStrategy(ABC):
    @abstractmethod
    def generate_schedule(self, teachers: List[Teacher], dates: List[date]) -> Schedule:
        pass

class BalancedSchedulingStrategy(SchedulingStrategy):
    def generate_schedule(self, teachers: List[Teacher], dates: List[date]) -> Schedule:
        # Implementation for balanced scheduling
        pass

class PrioritySchedulingStrategy(SchedulingStrategy):
    def generate_schedule(self, teachers: List[Teacher], dates: List[date]) -> Schedule:
        # Implementation for priority-based scheduling
        pass
```

#### 4.2 Observer Pattern
Used for constraint validation:
```python
class ConstraintObserver(ABC):
    @abstractmethod
    def validate(self, schedule: Schedule) -> bool:
        pass

class AvailabilityConstraint(ConstraintObserver):
    def validate(self, schedule: Schedule) -> bool:
        # Validate teacher availability constraints
        pass
```

#### 4.3 Factory Pattern
Used for creating different types of constraints:
```python
class ConstraintFactory:
    @staticmethod
    def create_constraint(constraint_type: str, **kwargs) -> Constraint:
        if constraint_type == "availability":
            return AvailabilityConstraint(**kwargs)
        elif constraint_type == "special_date":
            return SpecialDateConstraint(**kwargs)
        # Add more constraint types as needed
```

### 5. Data Flow

#### 5.1 Schedule Generation Process
```mermaid
graph TD
    A[Start] --> B[Read Configuration]
    B --> C[Load Teacher Data]
    C --> D[Parse Constraints]
    D --> E[Generate Schedule]
    E --> F[Validate Schedule]
    F --> G{Valid?}
    G -->|Yes| H[Format Output]
    G -->|No| I[Apply Corrections]
    I --> E
    H --> J[Save Schedule]
    J --> K[Generate Reports]
    K --> L[End]
```

#### 5.2 Data Transformation Pipeline
1. **Input**: Excel file with teacher data and constraints
2. **Parsing**: Convert Excel data to domain objects
3. **Validation**: Check data integrity and constraints
4. **Processing**: Apply scheduling algorithm
5. **Optimization**: Balance workload distribution
6. **Formatting**: Apply presentation formatting
7. **Output**: Save to Excel with styling

### 6. Configuration Management
```yaml
# config/settings.yaml
schedule:
  start_date: "2026-01-18"
  end_date: "2026-06-28"
  days_of_week: [6]  # Sunday
  time: "10:00-11:00"
  room: "315"

formatting:
  teacher:
    abbreviation: "У"
    color: "00FF00"  # Green
  assistant:
    abbreviation: "П"
    color: "FFA500"  # Orange

constraints:
  min_teachers_per_date: 2
  special_dates:
    "2026-01-18":
      required_teacher: "Даня"
```

### 7. Error Handling and Logging
- **Validation Errors**: Data integrity issues
- **Constraint Violations**: Schedule constraint violations
- **IO Errors**: File read/write failures
- **Business Logic Errors**: Algorithm failures

### 8. Testing Strategy
- **Unit Tests**: Individual component testing
- **Integration Tests**: Component interaction testing
- **End-to-End Tests**: Full workflow testing
- **Data Validation Tests**: Data integrity testing

### 9. Extensibility Features
- **Plugin Architecture**: Support for custom scheduling algorithms
- **Configuration-Driven**: Most behavior controlled by configuration
- **Modular Design**: Easy to add new constraint types
- **API Layer**: Potential for web service integration

### 10. Performance Considerations
- **Caching**: Cache parsed data to avoid repeated file reads
- **Batch Processing**: Process multiple schedules efficiently
- **Memory Management**: Handle large datasets efficiently
- **Asynchronous Processing**: Non-blocking operations where appropriate

## Implementation Roadmap

### Phase 1: Core Refactoring
1. Extract data models
2. Separate data access logic
3. Create business logic components
4. Implement configuration management

### Phase 2: Enhanced Features
1. Add multiple scheduling strategies
2. Implement constraint validation framework
3. Add reporting capabilities
4. Improve error handling

### Phase 3: Advanced Functionality
1. Add web interface
2. Implement API layer
3. Add database persistence
4. Create admin dashboard

## Benefits of Proposed Architecture
1. **Maintainability**: Clear separation of concerns
2. **Extensibility**: Easy to add new features
3. **Testability**: Modular design enables comprehensive testing
4. **Scalability**: Supports larger datasets and more complex requirements
5. **Flexibility**: Configuration-driven behavior
6. **Reusability**: Components can be reused in other applications

## Conclusion
This architecture provides a solid foundation for a scalable, maintainable scheduling application. By separating concerns and using design patterns, we can create a system that is easy to understand, modify, and extend while maintaining high quality and reliability.