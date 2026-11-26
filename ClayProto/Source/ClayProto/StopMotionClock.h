#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "StopMotionClock.generated.h"

class UMaterialParameterCollection;

UCLASS()
class CLAYPROTO_API UStopMotionClock : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static constexpr double StepsPerSecond = 12.0;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

	UFUNCTION(BlueprintPure, Category = "StopMotion")
	int32 GetStep() const { return Step; }

private:
	UPROPERTY()
	TObjectPtr<UMaterialParameterCollection> StepCollection;

	int32 Step = INDEX_NONE;
};
