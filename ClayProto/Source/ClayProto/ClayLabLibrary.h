#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "ClayLabLibrary.generated.h"

UCLASS()
class CLAYPROTO_API UClayLabLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "ClayLab")
	static int32 FinishAllCompilation();

	UFUNCTION(BlueprintCallable, Category = "ClayLab")
	static TArray<FString> GetMaterialCompileErrors(UMaterialInterface* Material);
};
