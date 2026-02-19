#
# Copyright 2015 the original author or authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

##############################################################################
##
##  Gradle start up script for Windows (PowerShell)
##
##############################################################################

# Attempt to set APP_HOME
# Resolve links: $0 may be a link
$PRG = $PSCommandPath
if (-not $PRG) {
    $PRG = $MyInvocation.InvocationName
}

# Need this for relative symlinks.
while (Test-Path -PathType SymbolicLink $PRG) {
    $PRG = (Get-Item $PRG).Target
}

$APP_HOME = (Get-Item $PRG).Directory.FullName

$APP_NAME = "Gradle"
$APP_BASE_NAME = (Get-Item $PRG).BaseName

# Add default JVM options here. You can also use JAVA_OPTS and GRADLE_OPTS to pass JVM options to this script.
$DEFAULT_JVM_OPTS = "-Xmx64m", "-Xms64m"

# Find java.exe
if ($env:JAVA_HOME) {
    $JAVA_EXE = Join-Path $env:JAVA_HOME "bin\java.exe"
    if (-not (Test-Path $JAVA_EXE)) {
        Write-Host "ERROR: JAVA_HOME is set to an invalid directory: $env:JAVA_HOME" -ForegroundColor Red
        Write-Host ""
        Write-Host "Please set the JAVA_HOME variable in your environment to match the" -ForegroundColor Red
        Write-Host "location of your Java installation." -ForegroundColor Red
        exit 1
    }
} else {
    $JAVA_EXE = "java.exe"
    try {
        & $JAVA_EXE -version 2>&1 | Out-Null
    } catch {
        Write-Host "ERROR: JAVA_HOME is not set and no 'java' command could be found in your PATH." -ForegroundColor Red
        Write-Host ""
        Write-Host "Please set the JAVA_HOME variable in your environment to match the" -ForegroundColor Red
        Write-Host "location of your Java installation." -ForegroundColor Red
        exit 1
    }
}

# Setup the command line
$CLASSPATH = "$APP_HOME\gradle\wrapper\gradle-wrapper.jar"

# Build the command
$cmd = @(
    $JAVA_EXE
) + $DEFAULT_JVM_OPTS + @(
    $env:JAVA_OPTS,
    $env:GRADLE_OPTS,
    "-Dorg.gradle.appname=$APP_BASE_NAME",
    "-classpath",
    $CLASSPATH,
    "org.gradle.wrapper.GradleWrapperMain"
) + $args

# Execute Gradle
& $cmd[0] $cmd[1..($cmd.Length - 1)]
exit $LASTEXITCODE
