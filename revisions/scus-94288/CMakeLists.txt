cmake_minimum_required(VERSION 3.20)
project(BugsLifeRecompUsaOrig C CXX)

get_filename_component(BUGSLIFE_REPO_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../.." ABSOLUTE)
set(PSXRECOMP_ROOT "${BUGSLIFE_REPO_ROOT}/psxrecomp" CACHE PATH "psxrecomp framework checkout")
set(RECOMP_UI_ROOT "${BUGSLIFE_REPO_ROOT}/recomp-ui" CACHE PATH "recomp-ui checkout")

include("${PSXRECOMP_ROOT}/cmake/PsxTitle.cmake")
psxrecomp_add_title()
