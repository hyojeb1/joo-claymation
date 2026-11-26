#include "ClayFlyerCharacter.h"

#include "Animation/AnimSequenceBase.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "StopMotionClock.h"

AClayFlyerCharacter::AClayFlyerCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	AutoPossessPlayer = EAutoReceiveInput::Player0;
	Tags.Add(UStopMotionClock::PoseActorTag);

	GetCapsuleComponent()->InitCapsuleSize(55.0f, 60.0f);
	GetMesh()->SetRelativeLocationAndRotation(FVector(0.0, 0.0, -60.0), FRotator(0.0, -90.0, 0.0));

	bUseControllerRotationYaw = false;
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->DefaultLandMovementMode = MOVE_Flying;
	Move->MaxFlySpeed = 300.0f;
	Move->BrakingDecelerationFlying = 600.0f;
	Move->bOrientRotationToMovement = true;
	Move->RotationRate = FRotator(0.0, 360.0, 0.0);

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->SetUsingAbsoluteRotation(true);
	CameraBoom->SetWorldRotation(FRotator(-10.0, 120.0, 0.0));
	CameraBoom->TargetArmLength = 650.0f;
	CameraBoom->bDoCollisionTest = false;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 5.0f;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
}

void AClayFlyerCharacter::BeginPlay()
{
	Super::BeginPlay();
	GetCharacterMovement()->SetMovementMode(MOVE_Flying);
	if (LoopAnimation)
	{
		GetMesh()->PlayAnimation(LoopAnimation, true);
	}
}

void AClayFlyerCharacter::SetAutopilot(FVector WorldDirection)
{
	Autopilot = WorldDirection;
}

FVector AClayFlyerCharacter::KeyboardInput() const
{
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC)
	{
		return FVector::ZeroVector;
	}
	auto Axis = [PC](const FKey& Plus, const FKey& Minus)
	{
		return (PC->IsInputKeyDown(Plus) ? 1.0 : 0.0) - (PC->IsInputKeyDown(Minus) ? 1.0 : 0.0);
	};
	return FVector(Axis(EKeys::W, EKeys::S), Axis(EKeys::D, EKeys::A), Axis(EKeys::E, EKeys::Q));
}

void AClayFlyerCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const FVector Input = Autopilot + KeyboardInput();
	if (!Input.IsNearlyZero())
	{
		AddMovementInput(Input.GetSafeNormal());
	}
}
