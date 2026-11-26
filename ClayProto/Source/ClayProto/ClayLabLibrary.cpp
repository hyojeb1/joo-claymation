#include "ClayLabLibrary.h"

#include "AssetCompilingManager.h"
#include "Materials/MaterialInterface.h"
#include "MaterialShared.h"
#include "RHIShaderPlatform.h"
#include "ShaderCompiler.h"

int32 UClayLabLibrary::FinishAllCompilation()
{
	const int32 Pending = GShaderCompilingManager ? GShaderCompilingManager->GetNumRemainingJobs() : 0;
	FAssetCompilingManager::Get().FinishAllCompilation();
	if (GShaderCompilingManager)
	{
		GShaderCompilingManager->FinishAllCompilation();
	}
	return Pending;
}

TArray<FString> UClayLabLibrary::GetMaterialCompileErrors(UMaterialInterface* Material)
{
	TArray<FString> Errors;
	if (!Material)
	{
		Errors.Add(TEXT("null material"));
		return Errors;
	}
	FinishAllCompilation();
	if (const FMaterialResource* Resource = Material->GetMaterialResource(GMaxRHIShaderPlatform))
	{
		Errors = Resource->GetCompileErrors();
	}
	return Errors;
}
