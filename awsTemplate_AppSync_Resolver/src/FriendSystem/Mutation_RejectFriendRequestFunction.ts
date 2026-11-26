import {Context, util} from '@aws-appsync/utils';
import * as ddb from '@aws-appsync/utils/dynamodb'
import {DynamoDBKey, DynamoDBUpdateInput, operations, RemoveInput} from "@aws-appsync/utils/dynamodb";

interface RejectFriendRequest extends Record<string, any> {
    fromUser: string;
}

interface UserAttribute {
    Name: string,
    Value: string,
}

interface User {
    Username: string,
    Attributes: UserAttribute[],
}

interface RejectFriendRequest_Stash extends Record<string, any> {
    identityValue: string;
    user: User;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

export type RejectFriendRequestContext<
    TArgs extends Record<string, any> = RejectFriendRequest,
    TStash extends Record<string, any> = RejectFriendRequest_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = any,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

type key = {
    toUser: string;
    fromUser: string;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

export function request(ctx: RejectFriendRequestContext) {
    if (ctx.stash.friendStatus === 'ACTIVE#accepted') {
        util.error("You're already friends with that user. ", "AlreadyExists")
    }
    if (ctx.stash.friendStatus === 'PENDING#sent') {
        util.error("The friend request is sent by you. ", "AlreadyExists")
    }
    const key: DynamoDBKey<key> = {
        toUser: ctx.stash.identityValue,
        fromUser: ctx.stash.user.Username,
    }

    const removeInput: RemoveInput<key> = {
        key: key,
        condition: {
            or: [
                {
                    toUser: {
                        attributeExists: true,
                    }
                },
                {
                    fromUser: {
                        attributeExists: true,
                    }
                }
            ]

        }
    }

    return ddb.remove(
        removeInput
    )
}

export function response(ctx: RejectFriendRequestContext) {
    if (ctx.error) {
        util.error(ctx.error.message, ctx.error.type)
    } else {
        return ctx.result;
    }
}