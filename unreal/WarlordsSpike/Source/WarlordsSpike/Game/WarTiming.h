#pragma once

#include "ProfilingDebugging/CsvProfiler.h"

/**
 * Where the time of a frame goes, by system, for `CsvProfile` and
 * unreal/scripts/time_battle.sh: WAR_TIME(Combat) at the top of a function
 * adds a column War/Combat with its milliseconds in each frame.
 */
CSV_DECLARE_CATEGORY_MODULE_EXTERN(WARLORDSSPIKE_API, War);

#define WAR_TIME(Name) CSV_SCOPED_TIMING_STAT(War, Name)
